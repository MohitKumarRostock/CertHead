"""Publish only the reviewed public demonstration and evaluation materials."""
import argparse
from hashlib import sha256
from pathlib import Path
from subprocess import run
import sys
from zipfile import ZipFile,ZipInfo

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "validation"
SPACE = HERE / "space"


def standalone_worksheet():
    """Resolve the two files that do not accompany the standalone download."""
    source = (KIT / "INDEPENDENT_REVIEW.md").read_text(encoding="utf-8")
    base = "https://github.com/MohitKumarRostock/CertHead/blob/main/validation/"
    for name in ("check_math.py", "REPORT_TEMPLATE.md"):
        source = source.replace(f"]({name})", f"]({base}{name})")
    return source.encode("utf-8")


def prepare_explorer(path):
    """Format the Pages copy of the v2.0 study verified by CertHead v2.1.0."""
    # Community checks can build just the downloads, without the wind report.
    if not path.exists():
        return
    raw = path.read_bytes()
    header, marker, scripts = raw.partition(b"<script")
    if not marker or not scripts.startswith(b' id="trial" type="application/json">'):
        raise ValueError("Unexpected wind report structure")
    # Edit the static prose and the display strings separately from the trial data.
    # Repeated assembly must leave both the report and its scripts unchanged.
    prose = header.decode("utf-8")
    passages = (
        ('<h1>Nine checks passed in all five periods.</h1>',
         '<h1>Model selection and authorization</h1>'),
        ('When could CertHead respond?', 'When was the model authorized to issue predictions?'),
        ('Follow one prediction', 'How does authorization affect a prediction request?'),
        ('Why change a model that still passed?', 'When can a qualifying model be replaced?'),
        ('How fast was the local API?', 'How long did prediction and verification take?'),
        ('Data, assumptions and limits', 'Which assumptions limit the interpretation of the results?'),
        ('Choose assessment', 'Choose an evaluation period'),
        (
            '<title>CertHead 2.0 · Wind farm simulation</title>',
            '<title>CertHead v2.1.0 · Model selection and authorization</title>',
        ),
        (
            '<span class="pill">2.0</span>',
            '<span class="pill">v2.1.0</span>',
        ),
        (
            'Historical simulation · Shadow only',
            'Historical simulation · v2.0 wind study',
        ),
        (
            'Five delayed batches supported one model change. A nine-day gap in authorization blocked 36 requests while CertHead waited for labels.',
            'A model must qualify at evaluation and have current authorization to issue predictions. The wind simulation illustrates the distinction. The model selected in each period met all nine requirements. The service switched models once. It withheld 36 predictions during the nine days between expiry and the next decision.',
        ),
        (
            'Assessment readings',
            'Evaluation records',
        ),
        (
            'Delay to outcome',
            'Delay in receiving measured power',
        ),
        (
            'Served after first approval',
            'Requests served after initial authorization',
        ),
        (
            'The strip follows 1,931 scheduled requests in order. Its width represents request counts. The five decisions below were made when the corresponding assessment labels arrived.',
            'The bar represents 1,931 requests in chronological order. Each segment’s width is proportional to the number of requests with that outcome. Each of the five decisions followed receipt of the labels for one evaluation period.',
        ),
        (
            'Step through the actual simulated requests. Only the randomized symbol and its decoded output are visible here. Labels stay local.',
            'Select a simulated request to see whether the device sent a message. For authorized requests, the display shows the randomized message and the corresponding power estimate. The measured power remains on the device.',
        ),
        (
            'The minimum required saving was greater than 1 unit in both periods.',
            'The lower bound on savings had to exceed 1 unit per 1,000 records in two consecutive periods.',
        ),
        (
            'The encoder uses wind direction and speed to estimate same-interval active power. The direction-only reference predicts 400 or 560 kW and never flags. Target clipping is 0–1,600 kW.',
            'The fixed encoder extracts wind speed and direction. The candidate models use wind speed to estimate active power in the same ten-minute interval. The reference model uses only direction and predicts either 400 or 560 kW. Neither value triggers review. The study clips measured power to the range 0–1,600 kW.',
        ),
        (
            'Training and assessment use disjoint turbine-time records.',
            'Training and evaluation use disjoint records. Each record identifies one turbine and one measurement time.',
        ),
        (
            "The intervals cover the expected result of randomization on that fixed cohort, "
            "rounded outwards. Statistical coverage is at least 96% jointly over the release noise. "
            "Both privacy guarantees follow from the mechanisms.",
            "The seven performance bounds apply to fixed evaluation records and average over randomized predictions. "
            "The probability that all seven bounds hold simultaneously is at least 96% over the noise added for differential privacy. "
            "The display rounds lower bounds down and upper bounds up. The two privacy guarantees follow from the privacy mechanisms.",
        ),
        (
            "No new local messages were required for candidate comparisons.",
            "Comparing candidates required no additional messages from the device.",
        ),
        (
            "The earlier selection also passed when evaluated on the next disjoint batch in all four comparisons. "
            "Early readings in a new batch can precede the prior decision because labels arrive late. "
            "This check provides retrospective evidence for the frozen model.",
            "In each of the four comparisons, the model selected in one period met all nine requirements on the next evaluation set. "
            "The delay in receiving labels means that some measurements in that set predate the selection decision. "
            "These comparisons therefore assess performance retrospectively.",
        ),
        (
            "<footer>CertHead 2.0 &nbsp; · &nbsp; Simulated operation &nbsp; · &nbsp; No live authorization</footer>",
            "<footer>CertHead v2.1.0 verifies the v2.0 wind study. This simulation cannot authorize predictions.</footer>",
        ),
    )
    for before, after in passages:
        if prose.count(before) == 1 and after not in prose:
            prose = prose.replace(before, after, 1)
        elif before in prose or prose.count(after) != 1:
            raise ValueError("Unexpected wind report wording")
    # Historical decision labels follow the trial JSON. Preserve its bytes exactly.
    trial, end, presentation = scripts.partition(b"</script>")
    if not end:
        raise ValueError("Missing end of trial data")
    display = presentation.decode("utf-8")
    labels = (
        (
            "Head 6 expired on 6 June. The delayed batch arrived on 15 June, restoring service with head 0 after a second qualifying cost comparison. Both heads passed all nine checks.",
            "Authorization for head 6 expired on 6 June. The service withheld predictions until 15 June, when the evaluation labels arrived. Both models met all nine requirements. The second cost comparison supported replacing head 6 with head 0.",
        ),
        ("['Certify','Renew','Replace','Renew','Renew']", "['Certified','Renewed','Replaced','Renewed','Renewed']"),
    )
    for before, after in labels:
        if display.count(before) == 1 and after not in display:
            display = display.replace(before, after, 1)
        elif before in display or display.count(after) != 1:
            raise ValueError("Unexpected historical decision label")
    rendered = prose.encode("utf-8") + marker + trial + end + display.encode("utf-8")
    if rendered != raw:
        path.write_bytes(rendered)


def assemble(out):
    demo = out / "demo"
    downloads = out / "downloads"
    demo.mkdir(parents=True, exist_ok=True)
    downloads.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "-I", str(KIT / "build_kit.py"), "--out", str(downloads)],check=True)
    (downloads / "INDEPENDENT_REVIEW.md").write_bytes(standalone_worksheet())
    prepare_explorer(out / "explorer.html")
    page = (SPACE / "index.html").read_bytes()
    card = (SPACE / "README.md").read_bytes()
    for phrase in [b"sdk: static",b"app_file: index.html",b"arxiv:2612.36569",b"https://arxiv.org/abs/2612.36569"]:
        if phrase not in card:
            raise ValueError("Missing Space metadata or research attribution")
    if b"evaluation.html" not in page or b"/reach" not in page:
        raise ValueError("Missing participation links")
    (demo / "index.html").write_bytes(page)
    bundle = downloads / "CertHead-2.1.0-Space.zip"
    with ZipFile(bundle,"w") as z:
        for name,data in [("README.md",card),("index.html",page)]:
            info=ZipInfo(name)
            info.create_system=3
            info.external_attr=0o100644 << 16
            z.writestr(info,data)
    print(sha256(page).hexdigest(), "demo/index.html")


if __name__ == "__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--out",required=True,type=Path)
    assemble(arg.parse_args().out)
