import unicodedata
import re

def normalize_category(name: str) -> str:
    """
    Normalizes a category name:
    1. Trim whitespace.
    2. Convert to lowercase.
    3. Normalize unicode (NFKD) to separate accents.
    4. Remove non-alphanumeric characters (keep 0-9, a-z).
    """
    if not name:
        return ""
    
    # Trim and lower
    name = name.strip().lower()
    
    # Normalize unicode (decompose accents)
    name = unicodedata.normalize('NFKD', name)
    
    # Encode to ASCII bytes, ignoring non-ascii chars (accents are separated now so they are gone or separate)
    # Actually, simpler regex is better after NFKD
    # Remove anything that is not a-z or 0-9
    
    # We want to remove combining diacritical marks if we want "café" -> "cafe"
    # But user spec says "quitar acentos".
    # NFKD turns é into e + '
    # We can just filter for ascii alphanumeric.
    
    clean_name = "".join(c for c in name if c.isalnum())
    
    # Final pass to ensure only ascii (though isalnum on string might include other unicode nums)
    # Let's be strict as per requirement: "mantén 0-9 y a-z"
    clean_name = re.sub(r'[^a-z0-9]', '', clean_name)
    
    return clean_name
