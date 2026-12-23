"""Private task heads and operating certificates for a public frozen encoder."""
from .tree import PublicTree
from .contract import Contract
from .core import Client, Server, Bundle, fit_and_certify, verify, reconstruct
from .pool import fit_pool
from .sample import fit_sample
from .holdout import fit_fixed_holdout
from .comparison import compare, class_widths, gain_widths, union_failure
from .paired import paired_bounds, paired_rules
__all__ = ["PublicTree","Contract","Client","Server","Bundle","fit_and_certify",
           "verify","reconstruct","fit_sample","fit_fixed_holdout","fit_pool","compare","class_widths","gain_widths",
           "union_failure","paired_bounds","paired_rules"]
__version__ = "2.1.0"

from .assurance import Requirements, evaluate_requirements, verify_assurance
from .ledger import PrivacyLedger, BudgetExceeded, LimitMismatch, LedgerError
from .framework import TrustworthyAI, TaskModel
from .adapters import (IdentityEncoder, CallableEncoder, ONNXEncoder, SklearnEncoder,
                       TorchEncoder, TransformerEncoder)
__all__ += ["Requirements","evaluate_requirements","verify_assurance","PrivacyLedger",
            "BudgetExceeded","LimitMismatch","LedgerError","TrustworthyAI","TaskModel",
            "IdentityEncoder","CallableEncoder","ONNXEncoder","SklearnEncoder","TorchEncoder","TransformerEncoder"]

from .design import AutoDesigner, DesignResult, bit_partition, family_menu, verify_design
__all__ += ["AutoDesigner","DesignResult","bit_partition","family_menu","verify_design"]
from .numeric import fit_numeric
__all__ += ["fit_numeric"]

from .refinement import RepresentationRefiner, RefinementResult, verify_refinement, minimum_false_alarm
__all__ += ["RepresentationRefiner","RefinementResult","verify_refinement","minimum_false_alarm"]

from .dual import (DualTask, DualResult, verify_dual, reuse_refinement, OperatingRequirements)
from .dual_runtime import Decision, FlagCounter, RemoteDecoder, RemoteClient, DeviceClient
__all__ += ['DualTask','DualResult','verify_dual','reuse_refinement','OperatingRequirements',
            'preflight','Decision','FlagCounter','RemoteDecoder','RemoteClient','DeviceClient']

from .prospective import certify_prospective, verify_prospective, plan_joint
from .validation import replay as verify_validation
__all__ += ['certify_prospective','verify_prospective','verify_validation','plan_joint']

from .industrial import FieldTrial, FieldResult, verify_field, portfolio_bounds
__all__ += ["FieldTrial", "FieldResult", "verify_field", "portfolio_bounds"]

from .screen import preflight
from .deficiency import summary_deficiency
__all__ += ['summary_deficiency']

from .receiver import CertHead, ReceiverResult, verify_receiver, receiver_preflight
__all__ += ['CertHead','ReceiverResult','verify_receiver','receiver_preflight']
from .receiver_diagnostics import routing_diagnostics
__all__ += ['routing_diagnostics']
from .recheck import recheck, verify_recheck
__all__ += ['recheck','verify_recheck']
from .lifecycle import Lifecycle, verify_lifecycle, gain_decision
__all__ += ['Lifecycle', 'verify_lifecycle', 'gain_decision']
from .opportunity import family_risk_bounds
__all__ += ['family_risk_bounds']
from .adaptation import AutoHead, AutoResult, TrustRequirements, verify_auto
__all__ += ['AutoHead','AutoResult','TrustRequirements','verify_auto']

from .diagnose15 import diagnose, plan_assessment
from .refine15 import design_refinement, design_id, run_refinement, verify_refinement as verify_refined_trial
from .score15 import RefinedEncoder
__all__ += ['diagnose','plan_assessment','design_refinement','design_id',
            'run_refinement','verify_refined_trial','RefinedEncoder']

from .regression16 import RegressionResult, design_regression, run_regression, verify_regression
__all__ += ['RegressionResult','design_regression','run_regression','verify_regression']

from .upgrade17 import UpgradeResult, design_upgrade, run_upgrade, verify_upgrade
__all__ += ['UpgradeResult','design_upgrade','run_upgrade','verify_upgrade']

from .operations18 import OperationsResult, design_operations, run_operations, verify_operations
__all__ += ['OperationsResult','design_operations','run_operations','verify_operations']

from .renewal191 import Renewal, schedule as renewal_schedule, verify_renewal
__all__ += ['Renewal','renewal_schedule','verify_renewal']

from .sdk20 import Task, Inference, loopback
__all__ += ['Task', 'Inference', 'loopback']
