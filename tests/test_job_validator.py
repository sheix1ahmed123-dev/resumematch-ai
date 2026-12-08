from pathlib import Path

import pytest

from app.services.job_validator import JobInputError, validate_job_description


def test_accepts_fake_sample_job():
    path = Path(__file__).resolve().parents[1] / "samples" / "sample_job_description.txt"
    raw = path.read_text(encoding="utf-8")
    assert validate_job_description(raw) == raw.strip()


def test_preserves_technical_punctuation():
    raw = "We need a developer with C++, C#, .NET,\n and Node.js experience."
    result = validate_job_description(raw)
    assert result == "We need a developer with C++, C#, .NET, and Node.js experience."


@pytest.mark.parametrize("length", [49, 50, 10_000, 10_001])
def test_length_boundaries(length):
    sentence = "We build tools and write software for our customers. "
    raw = (sentence * (length // len(sentence) + 1))[:length - 1] + "."
    assert len(raw) == length

    if length in (50, 10_000):
        assert validate_job_description(raw) == raw
    else:
        with pytest.raises(JobInputError) as error:
            validate_job_description(raw)
        assert error.value.code == ("job_too_short" if length == 49 else "job_too_long")


@pytest.mark.parametrize(
    ("raw", "expected_code"),
    [
        ("", "job_too_short"),
        (" " * 60 + "SQL", "job_too_short"),
        ("!@#$" * 20, "job_unreadable"),
        ("PRIVATE_MARKER " * 8, "job_unreadable"),
        ("qwerty asdfgh zxcvbn plmokn yuiop fghjkl " * 2, "job_language"),
        (
            "Buscamos una persona para gestionar proyectos internos "
            "y preparar informes semanales.",
            "job_language",
        ),
    ],
)
def test_rejects_invalid_input_without_echoing_it(raw, expected_code):
    with pytest.raises(JobInputError) as error:
        validate_job_description(raw)

    assert error.value.code == expected_code
    assert "PRIVATE_MARKER" not in str(error.value)
    if raw.strip():
        assert raw.strip() not in str(error.value)
