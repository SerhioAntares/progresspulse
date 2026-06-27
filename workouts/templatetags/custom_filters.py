from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    print("dictionary:", dictionary)
    print("key:", key)
    if dictionary is None:
        return ''
    if not isinstance(dictionary, dict):
        return ''
    result = dictionary.get(key, '')
    return result