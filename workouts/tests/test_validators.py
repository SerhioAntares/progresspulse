"""Тесты для валидаторов приложения workouts."""

from django.test import TestCase
from django.core.exceptions import ValidationError
from workouts.validators import validate_no_special_chars, validate_no_forbidden_words

class ValidateNoSpecialCharsTest(TestCase):
    """Тесты для валидатора validate_no_special_chars."""

    def test_valid_text_with_letters(self) -> None:
        """Проверяет, что текст только с буквами проходит."""
        text = "examplefortest"
        try:
            validate_no_special_chars(text)
        except ValidationError:
            self.fail("Валидатор вызвал ошибку для корректного текста")
    
    def test_valid_text_with_spaces(self) -> None:
        """Проверяет, что текст с пробелами проходит."""
        text = "example for test"
        try:
            validate_no_special_chars(text)
        except ValidationError:
            self.fail("Валидатор вызвал ошибку для текста с пробелами")
    
    def test_valid_text_with_punctuation(self) -> None:
        """Проверяет, что текст с разрешенными знаками препинания проходит."""
        text = "example for test-_.,!?;:'()[]{}<>/\«»„“—–−*#+="
        try:
            validate_no_special_chars(text)
        except ValidationError:
            self.fail("Валидатор вызвал ошибку для текста с разрешенными знаками")
    
    def test_invalid_text_with_special_chars(self) -> None:
        """Проверяет, что текст с недопустимыми символами вызывает ошибку."""
        text = "example for test@☯⧗❤➑♫✔"
        with self.assertRaises(ValidationError):
            validate_no_special_chars(text)

class ValidateNoForbiddenWordsTest(TestCase):
    """Тесты для валидатора validate_no_forbidden_words."""

    def test_text_without_forbidden_words(self) -> None:
        """Проверяет, что текст без запрещенных слов проходит."""
        text = "Пример для теста"
        try:
            validate_no_forbidden_words(text)
        except ValidationError:
            self.fail("Валидатор вызвал ошибку для текста без запрещенных слов")
    
    def test_text_with_forbidden_word(self) -> None:
        """Проверяет, что текст с запрещенным словом вызывает ошибку."""
        text = "Оружие для примера"
        with self.assertRaises(ValidationError):
            validate_no_forbidden_words(text)
    
    def test_text_with_forbidden_word_uppercase(self) -> None:
        """Проверяет, что регистр не имеет значения."""
        text = "ОрУжИе для примера"
        with self.assertRaises(ValidationError):
            validate_no_forbidden_words(text)