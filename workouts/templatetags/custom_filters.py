"""Фильтр для работы со словарями в шаблонах."""

from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """
    Возвращает значение из словаря по ключу.

    Аргументы:
        dictionary (dict): словарь, из которого нужно получить значение
        key (str): ключ для поиска в словаре

    Возвращает:
        str: значение по ключу или пустая строка, если ключ не найден
    """
    if dictionary is None:
        return ""
    if not isinstance(dictionary, dict):
        return ""
    result = dictionary.get(key, "")
    return result
