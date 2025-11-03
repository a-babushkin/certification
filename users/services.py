def get_full_name(user):
    """Возвращает полное имя пользователя"""
    first_name = user.first_name or ""
    last_name = user.last_name or ""
    full_name = (first_name + " " + last_name).strip()
    return full_name if full_name else user.email
