import logging
import os
from logging.handlers import TimedRotatingFileHandler


_logger = None


def get_logger():

    global _logger


    if _logger is not None:
        return _logger


    _logger = logging.getLogger("AutoTest")
    _logger.setLevel(logging.INFO)


    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )


    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    _logger.addHandler(ch)


    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(current_dir)
    log_dir = os.path.join(project_dir, 'logs')
    os.makedirs(log_dir, exist_ok=True)

    log_path = os.path.join(log_dir, 'auto-test.log')
    fh = TimedRotatingFileHandler(
        filename=log_path,
        when='midnight',
        interval=1,
        backupCount=30,
        encoding='utf-8'
    )
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)
    fh.suffix = "%Y-%m-%d"
    _logger.addHandler(fh)

    return _logger
