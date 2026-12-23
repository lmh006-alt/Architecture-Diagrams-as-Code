import pytest
import yaml

from aws_diagram.config import load_config, validate_config


@pytest.fixture
def valid_config():
    return {
        "aws": {
            "region": "us-east-1",
            "tags": {
                "Project": "ArchitectureDiagramsAsCode"
            },
            "resource_types": ["vpc", "ec2"],
        },
        "output": {
            "directory": "output",
            "diagram_format": "png",
        },
    }


def test_validate_valid_config(valid_config):
    assert validate_config(valid_config) is None


def test_missing_aws_config(valid_config):
    del valid_config["aws"]

    with pytest.raises(ValueError, match="invalid aws"):
        validate_config(valid_config)


def test_missing_output_config(valid_config):
    del valid_config["output"]

    with pytest.raises(ValueError, match="invalid output"):
        validate_config(valid_config)


def test_unsupported_region(valid_config):
    valid_config["aws"]["region"] = "invalid-region"

    with pytest.raises(ValueError, match="Unsupported AWS region"):
        validate_config(valid_config)


@pytest.mark.parametrize("tags", [{}, [], None])
def test_invalid_tags(valid_config, tags):
    valid_config["aws"]["tags"] = tags

    with pytest.raises(ValueError, match="non-empty dictionary"):
        validate_config(valid_config)


@pytest.mark.parametrize(
    "tags",
    [{123: "value"}, {"Project": 123}],
)
def test_invalid_tag_types(valid_config, tags):
    valid_config["aws"]["tags"] = tags

    with pytest.raises(ValueError, match="must be strings"):
        validate_config(valid_config)


@pytest.mark.parametrize("resource_types", [[], None, "vpc"])
def test_invalid_resource_types(valid_config, resource_types):
    valid_config["aws"]["resource_types"] = resource_types

    with pytest.raises(ValueError, match="non-empty list"):
        validate_config(valid_config)


def test_unsupported_resource_type(valid_config):
    valid_config["aws"]["resource_types"] = ["invalid"]

    with pytest.raises(ValueError, match="Unsupported resource type"):
        validate_config(valid_config)


@pytest.mark.parametrize("directory", ["", "   ", None])
def test_invalid_output_directory(valid_config, directory):
    valid_config["output"]["directory"] = directory

    with pytest.raises(ValueError, match="Invalid output directory"):
        validate_config(valid_config)


def test_unsupported_diagram_format(valid_config):
    valid_config["output"]["diagram_format"] = "jpg"

    with pytest.raises(ValueError, match="Unsupported diagram format"):
        validate_config(valid_config)


def test_load_valid_config(tmp_path, valid_config):
    path = tmp_path / "settings.yaml"

    path.write_text(
        yaml.safe_dump(valid_config),
        encoding="utf-8",
    )

    assert load_config(path) == valid_config


def test_load_missing_config(tmp_path):
    path = tmp_path / "missing.yaml"

    with pytest.raises(
        FileNotFoundError, match="Configuration file not found"
    ):
        load_config(path)


@pytest.mark.parametrize("content", ["", "- vpc\n- ec2", "123"])
def test_load_invalid_config(tmp_path, content):
    path = tmp_path / "invalid.yaml"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid configuration file"):
        load_config(path)


def test_load_invalid_yaml(tmp_path):
    path = tmp_path / "invalid.yaml"
    path.write_text("aws: [", encoding="utf-8")

    with pytest.raises(yaml.YAMLError):
        load_config(path)
