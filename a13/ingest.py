"""Download the mirror files into data/raw/ and check sha256."""
import hashlib, pathlib, urllib.request
HF = "https://huggingface.co/datasets/defeatbeta/yahoo-finance-data/resolve/main/data/US/"
FILES = {"stock_sec_filing.parquet": "87c2f008e048b8e113ffa2deeb936ee4b61d79bdb698a2f4e8c642e54f35c198",
         "stock_prices.parquet": "ef14bb755dfe0b0223d8282786940dc942cc744448b8f7511c51c12068146d5f",
         "stock_dividend_events.parquet": "ce90a534d8832716b4435cd6c16b207f66bc8607af4e28e5d244a2f3d26cbf4f"}


def main():
    raw = pathlib.Path("data/raw"); raw.mkdir(parents=True, exist_ok=True)
    for f, h in FILES.items():
        if not (raw / f).exists():
            urllib.request.urlretrieve(HF + f, raw / f)
        print(f, "ok" if hashlib.sha256((raw / f).read_bytes()).hexdigest() == h else "WARNING: differs from the pinned file")


if __name__ == "__main__":
    main()
