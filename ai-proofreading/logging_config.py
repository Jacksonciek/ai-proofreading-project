'''
    Logging Configurations.
'''

import logging
import logging.config

LOGGING_CONFIG = {
    'version': 1,
    'formatters': {
        'default': {
            'format': '(%(asctime)s) [%(filename)s] %(levelname)s %(name)s: %(message)s',
        },
    },
    'handlers': {
        'console': {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "default"
        }
    },
    "root": {
        "level": "INFO",
        "handlers": ["console"]
    },
    "loggers": {
        "root2": {
            "level": "INFO",
            "handlers": ["console"],
            # Do not propagate messages to parent loggers 
            "propagate": False
        }
    }
}

logging.config.dictConfig(LOGGING_CONFIG)
cli_logger = logging.getLogger("root")


