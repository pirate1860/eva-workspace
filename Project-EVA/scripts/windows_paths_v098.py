"""Conservative Windows filename portability audit; not an OS acceptance test."""
import unicodedata
DEVICES={"CON","PRN","AUX","NUL",*(f"COM{i}" for i in "123456789¹²³"),*(f"LPT{i}" for i in "123456789¹²³")}
def component_issues(name):
    issues=[]
    if not isinstance(name,str):return ["not_text"]
    if not name or name in (".",".."):issues.append("empty_or_relative")
    if any(ord(c)<32 or c in '<>:"/\\|?*' for c in name):issues.append("forbidden_character")
    if name.endswith((" ",".")):issues.append("trailing_space_or_dot")
    if name.split(".",1)[0].rstrip(" ").upper() in DEVICES:issues.append("reserved_device")
    try:
        if len(name.encode("utf-16-le"))//2>255:issues.append("component_too_long")
    except UnicodeEncodeError:issues.append("invalid_unicode")
    return issues
def collision_key(name):
    return unicodedata.normalize("NFC",name).rstrip(" .").casefold()
