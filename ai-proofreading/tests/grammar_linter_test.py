
# Tests out whether the annotated text is the same as original.
import pytest
import re
from agents.prompt_format_id import EscapeTokens
import agents.proofread_llms as proof_llms
from agents.preprocessor import DocumentChunk
from collections import deque

from logging_config import cli_logger

bad_paragraphs = [
    "she dont like going to the store because it was far and raining outside. "
    "so she stayed but then her friend called and told her that there was a sale. "
    "so she go anyway with no umbrella and got very wet but happy.",

    "in the middle of the night when the dog bark loud it wake everybody up. "
    "then they was angry at it and didnt know why the dog bark. "
    "but later they see it was because the cat falled in the trash bin.",

    "this is a paragraph it don't have good structure because i is typing fast "
    "and forgets the punctuation and stuff. also the spelling sometime wrong "
    "but thats okay right.",

    "the computer not working so i try to fix but i press button. "
    "then screen go black and now i dont know what to do. "
    "maybe call someone but i think i break it.",

    "he was going to school and then he go to work. "
    "but he forget homework and his teacher angry. "
    "but he said he will do it later but she say no and give him a zero grade.",

    "we was at the party and it was very fun and the music is loud. "
    "everybody was dancing and then somebody spill juice on the speaker. "
    "and it go boom no more sound after that.",

    "my favorite food is pizza and i eat it all the time. "
    "sometime i put pineapples and sometime not. "
    "but its good either way you should try pizza.",

    "yesterday went i to the shop and saw many peoples buying stuffs. "
    "but the line was long so i leaved. "
    "then i came back but it was closed already.",

    "he don’t know how to cook but he trying anyway. "
    "so he put water in pan and add rice but forgot fire. "
    "then wait long time and nothing happen.",

    "the teacher told us to write an essay about something. "
    "so i write about space but i don’t know much. "
    "i just say stars is big and moon is like rock."
]


def remove_annotation(annotated_str : str) -> str:
    '''
        Remove formatted LLM annotations from annotation
    ''' 
    
    # Extract all of the <CHANGE> groups first
    pattern = re.compile(r'<CHANGE type="(?P<change_type>[^"]*)">(?P<metadata>.*?)</CHANGE>',
                         re.MULTILINE | re.DOTALL)
    old_pattern = re.compile(fr"{EscapeTokens.OLD_BEGIN}(.*?){EscapeTokens.OLD_END}",
                             re.MULTILINE | re.DOTALL)
    new_pattern = re.compile(fr"{EscapeTokens.NEW_BEGIN}(.*?){EscapeTokens.NEW_END}",
                             re.MULTILINE | re.DOTALL)
    comment_pattern = re.compile(fr"{EscapeTokens.COMMENT_BEGIN}(.*?){EscapeTokens.COMMENT_END}",
                                 re.MULTILINE | re.DOTALL)
    matches = re.findall(pattern, annotated_str)
    cli_logger.info(str(matches))

    old_substitutions : deque[str] = deque([])

    for match in re.finditer(pattern, annotated_str):
        type = match.group("change_type")
        inner = match.group("metadata")
        cli_logger.info("PATTERN: " + fr"{EscapeTokens.OLD_BEGIN}(.*?){EscapeTokens.OLD_END}")
        cli_logger.info(str(inner))
        
        if (not (old_match := re.search(old_pattern, inner))):
            pytest.fail(f"Cannot find pattern for {EscapeTokens.OLD_BEGIN} {EscapeTokens.OLD_END}")

        if (not (new_match := re.search(new_pattern, inner))):
            pytest.fail(f"Cannot find pattern for {EscapeTokens.NEW_BEGIN} {EscapeTokens.NEW_END}")
    
        if (not (comment := re.search(comment_pattern, inner))):
            pytest.fail(f"Cannot find pattern for {EscapeTokens.COMMENT_BEGIN} {EscapeTokens.COMMENT_END}")

        cli_logger.info("OLD SUBS:" + str(old_substitutions))
        cli_logger.info("OLD MATCH:" + str(old_match.group(0)))
        old_substitutions.append(old_match.group(1))

    cli_logger.info("OLD SUBS:" + str(old_substitutions))
    # Replace each instance one by one.
    def replace_match(match: re.Match[str]) -> str:
        return old_substitutions.popleft()
        
    return re.sub(pattern, replace_match, annotated_str)


@pytest.mark.parametrize('paragraph', bad_paragraphs)
def test_grammar_annotation_individual(paragraph):
    '''
        Tests whether the original paragraph and the recovered
        annotated version matches, and also check for the quality
        of grammar checking.
    '''
    linter_result = proof_llms.GrammarLinter.process_batch(paragraph)
    paragraph_chunk : proof_llms.ParagraphChunkResult = linter_result[0]
    
    original = paragraph    
    annotated = paragraph_chunk.annotated_text
    recovered = remove_annotation(annotated)
    
    cli_logger.info("=" * 30)
    cli_logger.info(f"Original: \n{original}")
    cli_logger.info("=" * 30)
    cli_logger.info(f"Annotated: \n{annotated}")
    cli_logger.info("=" * 30)
    cli_logger.info(f"Recovered: \n{recovered}")
    
    # Assert if original is the same as recovered text
    assert(original == recovered)
    

