import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
fomatter = logging.Formatter(
    "[%(asctime)s][%(levelname)s|%(filename)s:%(lineno)s] > %(message)s"
)
hanler = logging.StreamHandler()
hanler.setFormatter(fomatter)
logger.addHandler(hanler)
