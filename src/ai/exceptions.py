from fastapi import status

from src.ai.analysable import UnanalysableReason
from src.ai.constants import LANGUAGE_NAMES, Language
from src.exceptions import AppException


class CardGenerationFailedException(AppException):
    def __init__(
        self,
        message: str = "Failed to generate a valid card",
        status_code: int = status.HTTP_422_UNPROCESSABLE_CONTENT,
    ) -> None:
        super().__init__(message, status_code)


class WritingTaskGenerationFailedException(AppException):
    def __init__(self) -> None:
        super().__init__(
            "Couldn't generate a usable writing task. Please try again.",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
        )


class DraftNotFoundException(AppException):
    def __init__(self) -> None:
        super().__init__("Draft not found.", status.HTTP_404_NOT_FOUND)


class DraftCompletedException(AppException):
    def __init__(self) -> None:
        super().__init__(
            "This draft is already completed and accepts no further submissions.",
            status.HTTP_409_CONFLICT,
        )


class CardNotFoundException(AppException):
    def __init__(self) -> None:
        super().__init__("Card not found.", status.HTTP_404_NOT_FOUND)


class WritingTaskNotFoundException(AppException):
    def __init__(self) -> None:
        super().__init__(
            "Writing task not found.",
            status.HTTP_404_NOT_FOUND,
            field="writing_task_id",
        )


class WritingTaskMismatchException(AppException):
    def __init__(self, mismatched: str) -> None:
        super().__init__(
            f"This writing task was created for a different {mismatched} than the draft.",
            status.HTTP_409_CONFLICT,
            field="writing_task_id",
        )


class CorrectionNotAvailableException(AppException):
    def __init__(self) -> None:
        super().__init__(
            "Corrections can only be revealed for cards of an open draft's latest submission.",
            status.HTTP_409_CONFLICT,
        )


class UnanalysableSubmissionException(AppException):
    """Learning plan L28: a Submission turned away before analysis."""

    def __init__(self, reason: UnanalysableReason, language: Language) -> None:
        name = LANGUAGE_NAMES[language]
        message = (
            f"This Draft is too short to check. Write at least one full sentence in {name}."
            if reason == "too_short"
            else f"This doesn't look like {name}. Write your Draft in {name}; "
            "a word you don't know yet can stay in English."
        )
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_CONTENT, field="text")
        self.reason = reason
