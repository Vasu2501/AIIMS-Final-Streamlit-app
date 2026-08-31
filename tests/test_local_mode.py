import os
import sys

os.environ.pop('GROQ_API_KEY', None)
for name in ['chat_engine', 'doc_engine']:
    sys.modules.pop(name, None)

import chat_engine
import doc_engine

assert isinstance(chat_engine.get_response('demo-session', 'hello'), str)
assert isinstance(doc_engine.query_documents('stress'), str)
