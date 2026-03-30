from examples.patterns.abstract_factory.aws.factory import AwsInfraFactory
from examples.patterns.abstract_factory.base import InfraFactory
from examples.patterns.abstract_factory.local.factory import LocalInfraFactory


def get_infra(env: str) -> InfraFactory:
    match env:
        case "aws":   return AwsInfraFactory()
        case "local": return LocalInfraFactory()
        case _:       raise ValueError("unknown env")
