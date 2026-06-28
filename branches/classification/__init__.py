"""
Classification branch for the inventory optimization system.
Implements classification analysis as part of the Classification branch.
"""
from .classifier import ClassifierProcessor, create_classifier
from .abc_analyzer import ABCAnalyzer, create_abc_analyzer, ABCAnalysisResult
from .xyz_analyzer import XYZAnalyzer, create_xyz_analyzer, XYZAnalysisResult
from .fsn_analyzer import FSNAnalyzer, create_fsn_analyzer, FSNAnalysisResult
from .combined_classifier import CombinedClassifier, create_combined_classifier, CombinedClassificationResult

__all__ = [
    # Main classifier
    'ClassifierProcessor',
    'create_classifier',

    # ABC Analysis
    'ABCAnalyzer',
    'create_abc_analyzer',
    'ABCAnalysisResult',

    # XYZ Analysis
    'XYZAnalyzer',
    'create_xyz_analyzer',
    'XYZAnalysisResult',

    # FSN Analysis
    'FSNAnalyzer',
    'create_fsn_analyzer',
    'FSNAnalysisResult',

    # Combined Classification
    'CombinedClassifier',
    'create_combined_classifier',
    'CombinedClassificationResult'
]