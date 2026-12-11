import importlib.metadata

import claudechestra_audio_mastering


def test_version_matches_package_metadata() -> None:
    assert claudechestra_audio_mastering.__version__ == importlib.metadata.version(
        "claudechestra-audio-mastering"
    )
    assert claudechestra_audio_mastering.__version__
