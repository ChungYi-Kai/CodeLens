def clean_names(names):
    cleaned = []
    for name in names:
        cleaned.append(name.strip().lower())
    return cleaned


print(clean_names(["  Alice ", "BOB", "  carol"]))
