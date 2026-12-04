from gevent import monkey

monkey.patch_all()

from data_pipeline import run_etl

if __name__ == "__main__":
    print("ETL démarré...")
    if hasattr(run_etl, "main"):
        run_etl.main()
    else:
        run_etl.run_once()
    print("ETL terminé.")