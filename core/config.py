"""
Configuration management for the inventory optimization system.
"""
import json
import yaml
import os
from typing import Dict, Any, Optional, Union
from pathlib import Path
from .exceptions import ConfigurationError


class ConfigurationLoader:
    """Loads and manages configuration for the inventory optimization system."""

    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize the configuration loader.

        Args:
            config_dir: Directory containing configuration files.
                       Defaults to 'config' in the package root.
        """
        if config_dir is None:
            # Default to config directory relative to this file
            self.config_dir = Path(__file__).parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)

        # Ensure config directory exists
        self.config_dir.mkdir(exist_ok=True)

        # Cache for loaded configurations
        self._config_cache: Dict[str, Any] = {}

    def load_config(self, config_name: str,
                   default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Load a configuration file.

        Args:
            config_name: Name of the configuration file (without extension)
            default: Default configuration to return if file not found

        Returns:
            Configuration dictionary

        Raises:
            ConfigurationError: If configuration file cannot be loaded or parsed
        """
        # Check cache first
        if config_name in self._config_cache:
            return self._config_cache[config_name].copy()

        # Try different file extensions
        extensions = ['.json', '.yaml', '.yml']
        config_file = None

        for ext in extensions:
            potential_file = self.config_dir / f"{config_name}{ext}"
            if potential_file.exists():
                config_file = potential_file
                break

        if config_file is None:
            if default is not None:
                self._config_cache[config_name] = default.copy()
                return default.copy()
            raise ConfigurationError(f"Configuration file '{config_name}' not found in {self.config_dir}")

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                if config_file.suffix == '.json':
                    config = json.load(f)
                elif config_file.suffix in ['.yaml', '.yml']:
                    config = yaml.safe_load(f)
                else:
                    raise ConfigurationError(f"Unsupported config file format: {config_file.suffix}")

            # Cache the configuration
            self._config_cache[config_name] = config.copy()
            return config.copy()

        except (json.JSONDecodeError, yaml.YAMLError) as e:
            raise ConfigurationError(f"Error parsing configuration file '{config_file}': {str(e)}")
        except Exception as e:
            raise ConfigurationError(f"Error loading configuration file '{config_file}': {str(e)}")

    def save_config(self, config_name: str, config: Dict[str, Any],
                   format: str = 'json') -> None:
        """
        Save a configuration to file.

        Args:
            config_name: Name of the configuration file (without extension)
            config: Configuration dictionary to save
            format: File format ('json' or 'yaml')
        """
        if format not in ['json', 'yaml']:
            raise ConfigurationError(f"Unsupported format: {format}. Use 'json' or 'yaml'")

        extension = '.json' if format == 'json' else '.yaml'
        config_file = self.config_dir / f"{config_name}{extension}"

        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                if format == 'json':
                    json.dump(config, f, indent=2, ensure_ascii=False)
                else:  # yaml
                    yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

            # Update cache
            self._config_cache[config_name] = config.copy()

        except Exception as e:
            raise ConfigurationError(f"Error saving configuration file '{config_file}': {str(e)}")

    def get_system_config(self) -> Dict[str, Any]:
        """Get the main system configuration."""
        return self.load_config('system', {
            'version': '1.0.0',
            'name': 'Inventory Optimization System',
            'description': 'A comprehensive inventory optimization system using hierarchical tree/branch structure',
            'processing_loop': {
                'max_iterations': 1000,
                'timeout_seconds': 300,
                'continue_on_error': True
            },
            'branches': {
                'data_collection_validation': {
                    'enabled': True,
                    'priority': 1
                },
                'classification': {
                    'enabled': True,
                    'priority': 2
                },
                'forecasting': {
                    'enabled': True,
                    'priority': 3
                },
                'optimization': {
                    'enabled': True,
                    'priority': 4
                },
                'execution': {
                    'enabled': True,
                    'priority': 5
                },
                'monitoring_control': {
                    'enabled': True,
                    'priority': 6
                }
            },
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'file': None  # None means console only
            }
        })

    def get_branch_config(self, branch_name: str) -> Dict[str, Any]:
        """Get configuration for a specific branch."""
        return self.load_config(f'branch_{branch_name}', {
            'enabled': True,
            'parameters': {}
        })