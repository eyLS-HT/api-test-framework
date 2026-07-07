def resolve_locale(data, locale):

    if isinstance(data, dict):
        keys = set(data.keys())
        if keys == {'cn', 'intl'}:
            return data.get(locale, data.get('cn'))
        return {k: resolve_locale(v, locale) for k, v in data.items()}
    elif isinstance(data, list):
        return [resolve_locale(item, locale) for item in data]
    return data