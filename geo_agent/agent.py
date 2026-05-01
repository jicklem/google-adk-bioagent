from google.adk.agents.llm_agent import Agent

import re
import gzip
import shutil
import urllib.request
import tarfile
from pathlib import Path
from constants import DATA_DOWNLOADS_DIR


def download_gse_soft(gse_id: str):
    """
    Download GSE SOFT file (Windows-safe).
    """
    gse_id = gse_id.upper()
    prefix = gse_id[:-3] + "nnn"

    url = (
        f"https://ftp.ncbi.nlm.nih.gov/geo/series/"
        f"{prefix}/{gse_id}/soft/{gse_id}_family.soft.gz"
    )

    outdir = Path(DATA_DOWNLOADS_DIR) / "geo" / gse_id
    outdir.mkdir(parents=True, exist_ok=True)

    gz_path = outdir / f"{gse_id}_family.soft.gz"
    soft_path = outdir / f"{gse_id}_family.soft"

    if not gz_path.exists():
        print(f"Downloading {url}")
        urllib.request.urlretrieve(url, gz_path)

    if not soft_path.exists():
        with gzip.open(gz_path, "rt", encoding="utf-8", errors="replace") as fin, \
             open(soft_path, "w", encoding="utf-8") as fout:
            shutil.copyfileobj(fin, fout)

    return soft_path


def extract_srr_accessions(soft_file: Path):
    """
    Parse GEO SOFT file and return sorted unique SRR accessions.
    """
    srrs = set()
    pattern = re.compile(r"SRR\d+")

    with open(soft_file, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            for match in pattern.findall(line):
                srrs.add(match)

    if not srrs:
        raise RuntimeError("No SRR accessions found in SOFT file")

    return sorted(srrs)

def download_geo_matrix_files(
    gse_id: str,
    outdir: str = "geo_matrix",
    extract_archives: bool = True,
):
    """
    Download and extract 10x-style matrix files from a GEO GSE.

    Handles:
      - loose matrix/barcodes/features files
      - .tar / .tar.gz / .tgz archives
      - nested GSM directories

    Returns
    -------
    dict with keys: matrix, barcodes, features
    """

    gse_id = gse_id.upper()
    prefix = gse_id[:-3] + "nnn"

    base_url = (
        f"https://ftp.ncbi.nlm.nih.gov/geo/series/"
        f"{prefix}/{gse_id}/suppl/"
    )

    outdir = Path(DATA_DOWNLOADS_DIR) / "geo" / gse_id
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"Scanning GEO suppl directory: {base_url}")
    html = urllib.request.urlopen(base_url).read().decode("utf-8")

    filenames = re.findall(r'href="([^"]+)"', html)
    if not filenames:
        raise RuntimeError("No files found in GEO suppl directory")

    downloaded = []

    for fname in filenames:
        if not fname.lower().endswith(
            (".mtx", ".mtx.gz", ".tsv", ".tsv.gz", ".tar", ".tar.gz", ".tgz")
        ):
            continue

        dest = outdir / fname
        if dest.exists():
            print(f"Already exists: {fname}")
        else:
            print(f"Downloading {fname}")
            urllib.request.urlretrieve(base_url + fname, dest)

        downloaded.append(dest)

    # --- Extract TAR archives ---
    if extract_archives:
        for f in downloaded:
            if tarfile.is_tarfile(f):
                extract_dir = outdir / f.name.replace(".", "_")
                extract_dir.mkdir(exist_ok=True)

                print(f"Extracting {f.name}")
                with tarfile.open(f) as tar:
                    tar.extractall(path=extract_dir)

    # --- Locate matrix components recursively ---
    matrices = []
    barcodes = []
    features = []

    for p in outdir.rglob("*"):
        name = p.name.lower()
        if name.startswith("matrix.mtx"):
            matrices.append(p)
        elif name.startswith("barcodes.tsv"):
            barcodes.append(p)
        elif name.startswith("features.tsv") or name.startswith("genes.tsv"):
            features.append(p)

    if not (matrices and barcodes and features):
        raise RuntimeError(
            "No complete 10x matrix found "
            "(matrix.mtx, barcodes.tsv, features/genes.tsv)"
        )

    # --- Heuristic: choose first matching triplet ---
    result = {
        "matrix": matrices[0],
        "barcodes": barcodes[0],
        "features": features[0],
    }

    print("Found matrix files:")
    for k, v in result.items():
        print(f"  {k}: {v}")

    return result

root_agent = Agent(
    model='gemini-flash-latest',
    name='geo_agent',
    description='A helpful data downloader for GEO datasets.',
    instruction='Download and process GEO datasets based on user queries. If the requested study is a bulk RNA-seq dataset, use the download_gse_soft tool to get the SOFT file and then extract SRR accessions. If the study has single-cell data with matrix files, use the download_geo_matrix_files tool to get the matrix.mtx, barcodes.tsv, and features/genes.tsv files and download_gse_soft tool to get the SOFT file.',
    tools=[download_gse_soft, extract_srr_accessions, download_geo_matrix_files]
)
