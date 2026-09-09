
from . import prompt_format_en as en_format
from . import prompt_format_id as id_format

from dataclasses import dataclass
from enum import Enum

class SupportedLanguages(Enum):
    ENGLISH = "english"
    INDONESIAN = "indonesian"

@dataclass
class LLMPrompts:
    GRAMMAR_SYS_PROMPT: str
    GRAMMAR_USER_PROMPT: str

LANG_MAPPINGS = {
    SupportedLanguages.ENGLISH: LLMPrompts(en_format.GRAMMAR_SYS_PROMPT,
                                           en_format.GRAMMAR_USER_PROMPT),
    
    SupportedLanguages.INDONESIAN: LLMPrompts(id_format.GRAMMAR_SYS_PROMPT,
                                                id_format.GRAMMAR_USER_PROMPT),
}

def get_prompt_set(lang: SupportedLanguages | str) -> LLMPrompts:
    
    if type(lang) == str:
        lang = lang.lower()
        
    try:
        lang_enum = SupportedLanguages(lang)
    except:
        raise ValueError(f"Error: Language \"{lang}\"Not Supported."
                         f"Supported Lanugages: {str(set(SupportedLanguages))}")
    
    return LANG_MAPPINGS[lang_enum]
    
    
    
    
    
    
    




