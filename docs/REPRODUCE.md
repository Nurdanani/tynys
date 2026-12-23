# Reproducing the work

## Option A: with the prepared data (no OpenAQ key)
1. `pip install -r service/requirements.txt` (and `pip install jupyter pandas matplotlib scikit-learn xgboost` for the notebooks).
2. Download the data bundle: `python tools/get_data.py <link to tynys_data_bundle.zip> --sha256 <checksum>`.
3. Run notebook 02 (`02_cleaning_and_features_v2`) and notebook 03 (`03_modeling_v2`) with Run All.
4. Start the service: `cd service && uvicorn app.main:app` (replay mode uses the files from step 2).

## Option B: from scratch
1. Create a free OpenAQ key, copy `.env.example` to `.env` and put the key there.
2. Run notebooks 01, 02, 03 in this order.

## For the authors: how to publish the data bundle
1. After running notebooks 01-03: `python tools/make_data_bundle.py` creates `tynys_data_bundle.zip` and prints its checksum.
2. On GitHub: Releases, new release, attach the zip, write the checksum in the description.
3. In notebook 01 run `python tools/add_prepared_data_cell.py` once, then write the release link into `DATA_URL` in the first cell.
4. Put the link and the checksum into the README.

## Order in the repository
`python tools/tidy_repo.py` shows what is old (extra notebooks, tool telemetry, caches); `--apply` does it. Final notebooks: 01_data_collection_clean, 02_cleaning_and_features_v2, 03_modeling_v2. Never commit `.env` (see `.gitignore`).
