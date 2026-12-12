import logging
import os
import sys

from .database import Base, engine
from .extractor import collect

logger = logging.getLogger(__name__)


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    cities = [c.strip() for c in os.getenv("CITY", "").split(",") if c.strip()]
    if not cities:
        logger.error("Variável de ambiente CITY não configurada.")
        return 1

    Base.metadata.create_all(bind=engine)
    saved = collect(cities)
    logger.info("Coleta finalizada: %d de %d cidades salvas.", saved, len(cities))
    return 0 if saved == len(cities) else 1


if __name__ == "__main__":
    sys.exit(main())
