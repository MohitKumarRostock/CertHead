"""One-record contracts and local inference. No network or model fitting."""

from fractions import Fraction
from importlib.util import find_spec
from pathlib import Path
import subprocess
import sys
import unittest

from certhead.adapters import (
    CallableEncoder, IdentityEncoder, ONNXEncoder, SklearnEncoder,
    TorchEncoder, TransformerEncoder,
)
from certhead.tree import PublicTree


ROOT = Path(__file__).resolve().parents[1]


class BasicAdapters(unittest.TestCase):
    def test_standard_library_import(self):
        code = ("import sys, certhead.adapters; "
                "assert not {'numpy','onnxruntime','sklearn','torch','transformers'} "
                ".intersection(sys.modules)")
        subprocess.run([sys.executable, "-B", "-S", "-c", code], cwd=ROOT/'src', check=True)

    def test_identity_and_custom(self):
        identity = IdentityEncoder("ordered-columns-v2")
        self.assertEqual(identity.encoder_id, "ordered-columns-v2")
        self.assertEqual(identity([1, Fraction(3, 2)]), (1.0, 1.5))
        self.assertEqual(identity(-3), (-3.0,))
        custom = CallableEncoder(lambda x: (v / 4 for v in x), encoder_id="custom-v1")
        encoded = custom([0, 2, 4])
        self.assertEqual(encoded, (0.0, 0.5, 1.0))
        self.assertTrue(all(type(x) is float for x in encoded))
        tree = PublicTree(3, ((1, 0.5),))
        self.assertEqual(tree.route(encoded), 0)
        self.assertEqual(tree.route(custom([0, 3, 4])), 1)

    def test_rejects_invalid_identifiers_and_outputs(self):
        for name in ("", "   ", "a"*201, None, 123):
            with self.assertRaises(ValueError):
                IdentityEncoder(name)
        for row in ([], [True], [1 + 1j], "123", {1, 2}, {"k": 1},
                    [[1, 2]], [float("inf")], [float("nan")], [10**500], None):
            with self.subTest(row=row), self.assertRaises(ValueError):
                IdentityEncoder()(row)
        with self.assertRaises(TypeError):
            CallableEncoder(None, encoder_id="v1")

    def test_hash_mismatch_before_runtime_load(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            ONNXEncoder(Path(__file__), sha256="0"*64, encoder_id="test",
                        preprocess=lambda x: x)

    @unittest.skipUnless(find_spec("sklearn"), "Requires scikit-learn")
    def test_sklearn(self):
        import numpy as np
        from sklearn.exceptions import NotFittedError
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import FunctionTransformer, StandardScaler
        with self.assertRaises(NotFittedError):
            SklearnEncoder(StandardScaler(), encoder_id="unfitted")
        square = SklearnEncoder(FunctionTransformer(np.square), encoder_id="squared-v1")
        self.assertEqual(square([-1, 2]), (1.0, 4.0))
        # Fixed public coefficients for a one-feature binary logistic model.
        model = LogisticRegression()
        model.classes_ = np.array([0, 1])
        model.coef_, model.intercept_, model.n_features_in_ = np.array([[1.]]), np.array([0.]), 1
        probabilities = SklearnEncoder(model, method="predict_proba", encoder_id="logistic-v1")
        self.assertEqual(probabilities([0]), (0.5, 0.5))
        self.assertGreater(probabilities([1])[1], 0.5)
        with self.assertRaises(ValueError):
            SklearnEncoder(model, method="fit", encoder_id="unsafe")


@unittest.skipUnless(find_spec("torch"), "Requires PyTorch")
class TorchAdapters(unittest.TestCase):
    def test_singleton_mapping_and_eval(self):
        import torch
        class Local(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.factor = torch.nn.Parameter(torch.tensor(2.0))
                self.dropout = torch.nn.Dropout(p=1.0)

            def forward(self, x):
                if not torch.is_inference_mode_enabled():
                    raise AssertionError("Inference mode required")
                return {"features": self.dropout(x) * self.factor}

        model = Local()
        encode = TorchEncoder(model, encoder_id="local-v1",
                              preprocess=lambda row: {"x": torch.tensor(row)},
                              select=lambda out: out["features"])
        self.assertEqual(encode([[1., 2.]]), (2., 4.))
        self.assertFalse(model.factor.requires_grad)
        with self.assertRaises(ValueError):
            encode([[1.], [2.]])
        model.train()  # Set the mode only. No updates are made.
        with self.assertRaises(ValueError):
            encode([[1.]])

    def test_transformer_pooling(self):
        import torch
        class Local(torch.nn.Module):
            def forward(self, x, attention_mask=None):
                return {"last_hidden_state": x, "logits": x[:, 1]}

        def text_processor(text, **kwargs):
            return {"x": torch.tensor([[[1., 3.], [3., 1.], [9., 9.]]]),
                    "attention_mask": torch.tensor([[1, 1, 0]])}

        def image_processor(images, **kwargs):
            return {"x": torch.tensor([images], dtype=torch.float32)}

        for pooling, expected in (("first", (1., 3.)), ("mean", (2., 2.)), ("logits", (3., 1.))):
            encoder = TransformerEncoder(Local(), text_processor, modality="text",
                                         pooling=pooling, encoder_id="text-" + pooling)
            self.assertEqual(encoder("test"), expected)
        vision = TransformerEncoder(Local(), image_processor, modality="vision",
                                    pooling="mean", encoder_id="image-mean")
        self.assertEqual(vision([[1, 2], [3, 4]]), (2., 3.))
        with self.assertRaises(ValueError):
            vision("remote-url")


if __name__ == "__main__":
    unittest.main()
