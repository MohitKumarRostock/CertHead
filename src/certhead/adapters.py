"""Local adapters for one-record inference with a fixed public encoder.

Each call returns a nonempty tuple of finite floats. The caller controls the
model, preprocessing and version identifier. These adapters never fetch or
train models. They do not privatize the representations. See ENCODERS.md.
"""

from collections.abc import Mapping, Set
from hashlib import sha256 as _sha256
from math import isfinite
from numbers import Real
from pathlib import Path


__all__ = ["IdentityEncoder", "CallableEncoder", "ONNXEncoder", "SklearnEncoder",
           "TorchEncoder", "TransformerEncoder"]


def _vector(value):
    """Accept a real scalar or one flat, ordered vector. Never merge records."""
    if hasattr(value, "tolist"):
        value = value.tolist()
    if isinstance(value, Real):
        value = (value,)
    if isinstance(value, (str, bytes, bytearray, Mapping, Set)):
        raise ValueError("Expected an ordered numeric vector")
    result = []
    try:
        for x in value:
            if isinstance(x, bool) or not isinstance(x, Real):
                raise ValueError("Expected a flat real vector")
            number = float(x)
            if not isfinite(number):
                raise ValueError("Encoder returned a nonfinite feature")
            result.append(number)
    except (TypeError, OverflowError):
        raise ValueError("Expected a finite real scalar or flat vector") from None
    if not result:
        raise ValueError("Encoder returned no features")
    return tuple(result)


def _callback(function, name):
    if not callable(function):
        raise TypeError(f"{name} must be callable")
    return function


def _single(value):
    shape = getattr(value, "shape", ())
    if len(shape) < 1 or shape[0] != 1:
        raise ValueError("Expected a leading batch dimension of one")
    return value


class _Encoder:
    def __init__(self, encoder_id):
        if not isinstance(encoder_id, str) or not encoder_id.strip() or len(encoder_id) > 200:
            raise ValueError("Supply an encoder_id of 1 to 200 nonblank public characters")
        self._encoder_id = encoder_id

    @property
    def encoder_id(self):
        return self._encoder_id


class IdentityEncoder(_Encoder):
    """Pass through a numeric row in a fixed, publicly specified feature order."""

    def __init__(self, encoder_id="identity-v1"):
        super().__init__(encoder_id)

    def __call__(self, raw):
        return _vector(raw)


class CallableEncoder(_Encoder):
    """Wrap a trusted, record-local function returning one scalar or vector."""

    def __init__(self, function, *, encoder_id):
        super().__init__(encoder_id)
        self._function = _callback(function, "function")

    def __call__(self, raw):
        return _vector(self._function(raw))


class ONNXEncoder(_Encoder):
    """Run a local, self-contained ONNX graph on CPU using hash-checked bytes.

    preprocess returns one batched array or a mapping of named batched arrays.
    postprocess, if supplied, receives the selected output without its batch axis.
    """

    def __init__(self, path, *, sha256, encoder_id, preprocess, output_name=None,
                 postprocess=None):
        super().__init__(encoder_id)
        self._preprocess = _callback(preprocess, "preprocess")
        self._postprocess = None if postprocess is None else _callback(postprocess, "postprocess")
        raw = Path(path).read_bytes()
        if not isinstance(sha256, str) or _sha256(raw).hexdigest() != sha256.lower():
            raise ValueError("ONNX file does not match its expected SHA-256")

        import numpy as np
        import onnxruntime as ort
        self._np = np
        options = ort.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
        self._session = ort.InferenceSession(raw, sess_options=options,
                                             providers=["CPUExecutionProvider"])
        self._inputs = tuple(x.name for x in self._session.get_inputs())
        outputs = tuple(x.name for x in self._session.get_outputs())
        if output_name is None and len(outputs) == 1:
            output_name = outputs[0]
        if not self._inputs or output_name not in outputs:
            raise ValueError("Expected graph inputs and a valid, unambiguous output_name")
        self._output = output_name

    def __call__(self, raw):
        inputs = self._preprocess(raw)
        if not isinstance(inputs, Mapping):
            if len(self._inputs) != 1:
                raise ValueError("A multi-input graph requires a mapping of named inputs")
            inputs = {self._inputs[0]: inputs}
        if set(inputs) != set(self._inputs):
            raise ValueError("Preprocessor keys do not match ONNX graph inputs")
        feed = {k: _single(self._np.asarray(v)) for k, v in inputs.items()}
        (out,) = self._session.run([self._output], feed)
        row = _single(out)[0]
        if self._postprocess is not None:
            return _vector(self._postprocess(row))
        return _vector(self._np.asarray(row).reshape(-1))


class SklearnEncoder(_Encoder):
    """Use a prefit, read-only estimator on a single row or document."""

    def __init__(self, estimator, *, encoder_id, method="transform"):
        super().__init__(encoder_id)
        if method not in ("transform", "predict_proba"):
            raise ValueError("method must be transform or predict_proba")
        from sklearn.utils.validation import check_is_fitted
        check_is_fitted(estimator)
        self._predict = _callback(getattr(estimator, method, None), method)

    def __call__(self, raw):
        output = _single(self._predict([raw]))
        if hasattr(output, "toarray"):
            output = output.toarray()
        if len(output.shape) != 2:
            raise ValueError("Expected a single output matrix of shape (1, features)")
        return _vector(output[0])


class TorchEncoder(_Encoder):
    """Experimental adapter for a dedicated, already-loaded PyTorch module.

    Construction switches the supplied module to evaluation mode and disables
    parameter gradients in place. preprocess must return a batch of one tensor
    or a mapping of named tensors. select chooses a batched output tensor.
    """

    def __init__(self, model, *, encoder_id, preprocess, select=None):
        super().__init__(encoder_id)
        self._preprocess = _callback(preprocess, "preprocess")
        self._select = None if select is None else _callback(select, "select")
        import torch
        if not isinstance(model, torch.nn.Module):
            raise TypeError("Expected an already-loaded torch.nn.Module")
        self._torch = torch
        self._model = model.eval().requires_grad_(False)

    def _extract(self, output, inputs):
        return self._select(output) if self._select is not None else output

    def _tensor(self, value):
        if not self._torch.is_tensor(value):
            raise ValueError("Expected one batched tensor")
        return _single(value)

    def __call__(self, raw):
        if any(m.training for m in self._model.modules()):
            raise ValueError("The encoder must stay in evaluation mode")
        with self._torch.inference_mode():
            inputs = self._preprocess(raw)
            if isinstance(inputs, Mapping):
                if not inputs or not all(isinstance(k, str) for k in inputs):
                    raise ValueError("Expected a nonempty mapping of named tensors")
                output = self._model(**{k: self._tensor(v) for k, v in inputs.items()})
            else:
                output = self._model(self._tensor(inputs))
            tensor = self._tensor(self._extract(output, inputs))
            return _vector(tensor.reshape(-1).cpu().tolist())


class TransformerEncoder(TorchEncoder):
    """Experimental PyTorch adapter for a local text or vision transformer.

    Supply a compatible tokenizer or image processor and CPU model. Use a
    named last_hidden_state for first/mean pooling or a named logits tensor.
    The supplied model is frozen in place as in TorchEncoder.
    """

    def __init__(self, model, processor, *, encoder_id, modality, pooling="first"):
        if modality not in ("text", "vision") or pooling not in ("first", "mean", "logits"):
            raise ValueError("Use text or vision with first, mean or logits pooling")
        self._modality, self._pooling = modality, pooling
        self._processor = _callback(processor, "processor")
        super().__init__(model, encoder_id=encoder_id, preprocess=self._prepare)

    def _prepare(self, raw):
        if self._modality == "text":
            if not isinstance(raw, str):
                raise ValueError("Supply one text string")
            inputs = self._processor(raw, return_tensors="pt", truncation=True)
        else:
            if isinstance(raw, (str, bytes, Path)):
                raise ValueError("Supply image pixels directly")
            inputs = self._processor(images=raw, return_tensors="pt")
        if not isinstance(inputs, Mapping):
            raise ValueError("Processor must return a mapping of batched tensors")
        return inputs

    def _extract(self, output, inputs):
        field = "logits" if self._pooling == "logits" else "last_hidden_state"
        value = output.get(field) if isinstance(output, Mapping) else getattr(output, field, None)
        tensor = self._tensor(value)
        if field == "logits":
            if tensor.ndim != 2:
                raise ValueError("Expected one vector of logits per item")
            return tensor
        if tensor.ndim != 3 or tensor.shape[1] == 0:
            raise ValueError("Expected nonempty hidden states of shape (1, tokens, features)")
        if self._pooling == "first":
            return tensor[:, 0, :]
        mask = inputs.get("attention_mask")
        if mask is None:
            return tensor.mean(dim=1)
        if mask.shape != tensor.shape[:2] or not mask.bool().any().item():
            raise ValueError("Expected a nonempty attention mask matching the hidden states")
        return tensor[0, mask[0].bool()].mean(dim=0, keepdim=True)
