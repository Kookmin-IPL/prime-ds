"""
Layer C — 공개 매니페스트로 논문의 분할·모델을 되살리고, 공개 피클과 전건 일치하는지 증명한다.

왜 이 스크립트가 있는가
----------------------
`s1_setup_layer_c_ames.py` 는 **다시 돌리면 안 된다**(README.md:131,
data/README.md:63). 새 Murcko 스캐폴드 분할을 뽑고 모델을 재학습하므로,
논문에 실린 모든 수치가 그 수치를 만든 코드와 분리된다. 즉 «다시 만들기» 는
재현 경로가 아니다.

그래서 재현은 **되살리기(restore)** 로 한다. 근거는 다음 한 가지다.

    data/ames_split_manifest.csv 는 data/README.md:56-59 의 모든 단계가
    **이미 반영된 최종 분할**이다.
        · 표준화 · InChIKey14 중복제거 · 라벨 상충 스캐폴드 제외   → 6,636건
        · 80:20 Murcko 스캐폴드 분할                              → 5,309 / 1,327
        · 학습셋과 ECFP4 가 완전 일치한 평가셋 27건 제외           → 1,300
        · Layer A 실측 DB 가 이미 보유한 12건 제외                 → 1,288
    매니페스트에는 그 결과(train 5,309 + validation 1,288 = 6,597행)만 들어 있다.

    따라서 **Layer A 실측 DB(cache/m7_empirical.db)가 없어도** 분할을 되살릴 수
    있다. 재배포 대상이 아닌 것(구조·라벨 파일, 모델 피클, Layer A 인덱스)을
    심사자가 갖고 있지 않아도 되는 이유가 바로 이것이다. 이 전제가 이 접근이
    성립하는 유일한 근거이며, 매니페스트가 «최종 분할» 이 아니라면 이 스크립트는
    성립하지 않는다.

    매니페스트에는 SMILES 가 없다(NOTICE §2 — 상위 데이터셋의 라이선스가 명시되지
    않아 InChIKey · 라벨 · 분할만 재배포). 구조는 TDC AMES 원자료에서 가져오고,
    `inchikey14` 로 조인한다.

⚠️ 공개 주의 — 이 스크립트는 **저장소 안 data/ 에 구조·라벨을 쓴다**
--------------------------------------------------------------------
    .gitignore:22-26 은 Ames 구조·라벨을 공개하지 않으려고
        논문자료/01_데이터셋/ames.csv
        논문자료/01_데이터셋/ames_train.csv
        논문자료/01_데이터셋/ames_validation.csv
    를 막아 두었다. 그런데 **보호가 `논문자료/` 에만 걸려 있다.**
    .gitignore:41-42 의 `data/CID*` · `data/*/` 는 `data/` 의 하위 폴더와
    CID 파일만 막으므로, `data/ames_train.csv` 처럼 **data/ 에 평평하게 떨어지는
    파일은 막히지 않는다.** 그대로 `git add -A` 하면 .gitignore:22-23 이 막으려던
    바로 그 자료가 공개된다.

    이 스크립트는 s2:54·s4:52·s5:52 가 거기서 읽기 때문에 data/ 에 써야 한다.
    그래서 쓸 때마다 경고를 띄운다. **저장소에 올리기 전에 .gitignore 에 아래를
    더해 두십시오** (24-26행 바로 아래):

        data/ames.csv
        data/ames.tab
        data/ames_train.csv
        data/ames_validation.csv

    `data/ames*` 로 쓰면 **안 된다** — 공개해야 하는
    `data/ames_split_manifest.csv` 까지 막힌다.

    `data/frozen/` 은 .gitignore:42 의 `data/*/` 가 이미 막는다(하위 폴더).
    TDC 원자료 캐시 기본값도 `cache/tdc` 로 두었다 — `cache/` 는 .gitignore:32 가
    통째로 막는다. 그래서 `--tdc-path` 기본값으로 `data/` 를 쓰지 않는다.

하는 일
-------
 1. data/ames_split_manifest.csv 를 읽는다 (저장소 안. `논문자료/` 가 아니다)
      · 헤더는 `inchikey14,inchikey,label,split` (파일을 직접 열어 확인, 261202)
      · 열이 없으면 무엇이 있는지 찍고 멈춘다
      · **행 수와 분할 건수도 대조해, 문서값과 다르면 멈춘다**
        (6,597 = train 5,309 + validation 1,288, 양성·음성까지 — 매니페스트가
         바뀌면 복원 결과가 논문과 달라지므로 바로 드러나야 한다)
 2. TDC AMES 원자료를 받아 **s1 과 똑같이** 표준화하고 InChIKey14 를 계산한다
      · LargestFragmentChooser → Uncharger → TautomerEnumerator.Canonicalize
      · InChIKey 앞 14자(연결성 블록)로 중복 제거 — **첫 등장 행을 남긴다**
      · 라벨이 상충하는 골격은 통째로 제외
    (s1:177-206 / s1:388-422 와 같은 처리. p74_structure_standardize.py 의
     정의와도 글자 그대로 같다)
 3. 매니페스트와 `inchikey14` 로 조인한다.
    **조인 실패가 한 건이라도 있으면 수와 예시를 보고하고 멈춘다.**
    라벨이 매니페스트와 다른 건도 같다. 조용히 넘어가지 않는다.
 4. 복원된 train 5,309 / validation 1,288 을 **s1 과 같은 네 자리**에 쓴다
      논문자료/01_데이터셋/ames_train.csv        s11:79-80 · s12:50 · p73:43 이 읽음
      논문자료/01_데이터셋/ames_validation.csv
      data/ames_train.csv                        s2:54 가 읽음
      data/ames_validation.csv                   s4:52 · s5:52 가 읽음
    그리고 동결본 data/frozen/ames_validation_v1.csv (+ .sha256) 을 다룬다
    (s2:56 · s4:50-51 · s5:53 이 읽음)
      · 없으면 만든다 (s1:731-744 와 같은 형식)
      · **있으면 덮어쓰지 않고 SHA-256 을 대조한다** — s1 은 덮어썼지만(s1:722-730),
        이 스크립트에게 그 파일은 «논문의 동결본» 이므로 건드리지 않는다
    쓴 파일마다 SHA-256 을 찍고, 위 .gitignore 경고를 그 자리에서 다시 띄운다
 5. 지문(2048-bit Morgan radius 2)을 만들고
    RandomForestClassifier(n_estimators=100, random_state=0) 을 학습한다
    (s1:69-70 → s1:587)
 6. **대조(이 스크립트의 핵심)**
    models/ames_ecfp_rf.pkl 이 있으면 불러와, 복원한 검증셋 1,288건에 대해
    두 모델의 **예측 라벨**과 **양성 확률**을 비교하고 **전건 일치를 판정**한다.
      · 불일치가 있으면 건수와 화합물을 보고하고 종료코드 3 으로 끝낸다
      · 피클이 없거나 --no-verify 면 **종료코드 4**(= 대조를 건너뜀)로 끝낸다.
        0 과 구분한다 — CI 에서 «통과» 로 오해하지 않도록
 7. 새로 학습한 모델은 **공개 피클을 덮어쓰지 않고** models/ames_ecfp_rf_restored.pkl
    로 따로 저장한다

대조가 통과하면 / 실패하면
-------------------------
  통과 — 공개된 것(매니페스트 + TDC 원자료 + 이 저장소의 코드)만으로 논문의 분할과
         **Layer C 모델**이 되살아난다는 뜻이다. 재현 경로가 증명된다.
  실패 — 공개물만으로는 되살릴 수 없다는 뜻이다. 그때는 모델 피클 자체를
         (예: Zenodo 로) 올리는 것이 유일한 재현 경로라는 근거가 된다.

         실패 원인은 **이 순서로** 의심한다.
           ① **학습 행 순서** — 가장 먼저 본다. `--row-order manifest` 로 한 번 더
              돌려 가린다 (아래 「행 순서」 참조). 4단계의 SHA-256 대조가
              기준값과 함께 있으면 **학습 전에** 가려낼 수 있다
           ② **scikit-learn 버전** — 배포/requirements-dist.txt 가
              `scikit-learn==1.9.0` 에 못을 박아 두었다 (피클 안에
              `_sklearn_version='1.9.0'` 이 기록되어 있다)
           ③ **RDKit 버전** — `rdkit==2026.3.6`. 호변이성체 정규화 결과가 달라지면
              InChIKey14 부터 어긋난다(그 경우 3단계 조인에서 먼저 걸린다)

         이 스크립트가 증명하는 것은 **Layer C 한 계층**의 재현이다. Layer A
         실측 DB(cache/m7_empirical.db)와 적용범위 캐시(cache/ad_train_fps.pkl)는
         별개이므로, 전건 일치가 나와도 «논문 전체가 재현된다» 는 뜻은 아니다.

행 순서 — 조용히 틀리기 가장 쉬운 곳
-----------------------------------
RandomForest 는 학습 행의 **순서**에 따라 다른 숲을 만든다(부트스트랩 표본이
난수열을 행 인덱스에 대응시키므로). s1 의 학습셋 순서는

    표준화·중복제거를 거친 프레임(`clean`)의 **원자료 등장 순서**를
    그대로 유지한 뒤, 스캐폴드 분할 결과를 `frame.iloc[sorted(tr_idx)]` 로
    오름차순 선택한 순서 (s1:250-251)

이다. 학습셋은 그 뒤로 줄지 않는다 — ECFP 완전일치 27건과 Layer A 보유 12건
제외는 `test_df` 에만 적용된다(s1:504-505, s1:555). 즉 **매니페스트의 행
순서가 아니라 TDC 원자료의 행 순서**다. 이 스크립트는 기본값
(`--row-order source`)에서 그 순서를 재현한다. 대조가 실패하면
`--row-order manifest` 로도 한 번 돌려 보고, 어느 쪽이 맞는지 보고하면 된다.

필요한 것
---------
  · 네트워크 — **2 단계에서 필요하다.** TDC AMES 원자료(Harvard Dataverse,
    doi:10.7910/DVN/21LKWG)를 내려받는다. `--input` 으로 이미 받아 둔 파일을
    주면 네트워크가 필요 없다.
  · 패키지 — rdkit, scikit-learn, pandas, numpy (requirements.txt)
             TDC 로더를 쓸 때만 **PyTDC** 가 추가로 필요하다 — **선택 의존**이다.
             `pip install PyTDC`. 배포본 고정판(배포/requirements-dist.txt)에는
             넣지 않는다: 논문 수치를 내는 환경에 네트워크 의존을 더하지 않는다.
             `--input` 으로 파일을 주면 PyTDC 없이 돌아간다.
  · 시간 — TautomerEnumerator.Canonicalize 가 느리다. 7,278 구조 표준화와
           6,597+5,309 건 지문·학습을 합쳐 **수 분~수십 분**이 걸린다.
           # 확인 필요: 실제 소요 시간은 이 환경에서 측정하지 못했다.

사용법
------
    python s27_restore_split_from_manifest.py
        TDC 로더로 원자료를 받아 복원하고, 공개 피클이 있으면 대조한다

    python s27_restore_split_from_manifest.py --input data/ames.tab
        이미 받아 둔 원자료 파일을 쓴다 (네트워크 불필요)

    python s27_restore_split_from_manifest.py --row-order manifest
        학습셋 행 순서를 매니페스트 순서로 바꿔 본다 (대조 실패 시 원인 가리기용)

    python s27_restore_split_from_manifest.py --no-verify
        복원만 하고 공개 피클 대조를 건너뛴다 (종료코드 4)

    논문자료 폴더를 다른 곳에 두셨다면 환경변수로 알려 주십시오.
        set PRIME_PAPER_DIR=<논문자료 폴더의 전체 경로>

결과물
------
    논문자료/01_데이터셋/ames_train.csv          복원된 학습셋 5,309건
    논문자료/01_데이터셋/ames_validation.csv     복원된 검증셋 1,288건
    논문자료/01_데이터셋/ames_restore_report.txt 이 실행의 기록 (화면 출력과 같은 내용)
    data/ames_train.csv                          위와 같은 내용 (s2 가 읽는 자리)
    data/ames_validation.csv                     위와 같은 내용 (s4·s5 가 읽는 자리)
    data/frozen/ames_validation_v1.csv           동결본. **있으면 덮어쓰지 않고 대조만**
    data/frozen/ames_validation_v1.sha256        위 파일을 새로 만들 때만 함께 만든다
    models/ames_ecfp_rf_restored.pkl             복원 학습 모델 (공개 피클을 덮어쓰지 않는다)

종료코드
--------
    0  복원 + 대조 **통과**
    1  준비물·입력 문제 (패키지 없음, 매니페스트 없음·건수 불일치, 원자료 문제 등)
    2  조인 실패 — 매니페스트 행을 원자료에서 되살리지 못함 / 라벨 불일치 /
       기존 동결본과 내용이 다름
    3  **대조 실패** — 복원 모델과 공개 피클의 예측이 다름
    4  복원은 됐지만 **대조를 건너뜀** — 공개 피클이 없거나 --no-verify
       (CI 에서 0 과 구분하기 위해 따로 둔다)
"""

from __future__ import annotations

import argparse
import hashlib
import os
import pickle
import sys
from pathlib import Path

# ── 경로 ──────────────────────────────────────────────────────────────
#  BASE  : 이 스크립트가 있는 폴더 = 프로젝트 루트
#  DATA  : 공개 원자료 — 저장소 안. PAPER 가 아니다 (s18:47 과 같은 꼴)
#  PAPER : 논문자료 폴더. 다른 곳에 두셨다면 환경변수로 알려 주십시오.
#            set PRIME_PAPER_DIR=<논문자료 폴더의 전체 경로>
BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
PAPER = Path(os.environ.get("PRIME_PAPER_DIR") or (BASE / "논문자료"))

MANIFEST_CSV = DATA / "ames_split_manifest.csv"

# 쓰는 자리 — s1:60-62 와 s11:79-80 양쪽을 다 채운다 (4단계 주석 참조)
OUT_DIR = PAPER / "01_데이터셋"
OUT_TRAIN = OUT_DIR / "ames_train.csv"
OUT_VALID = OUT_DIR / "ames_validation.csv"
OUT_REPORT = OUT_DIR / "ames_restore_report.txt"

DATA_TRAIN = DATA / "ames_train.csv"              # s2:54 가 읽는다
DATA_VALID = DATA / "ames_validation.csv"         # s4:52 · s5:52 가 읽는다
FROZEN_DIR = DATA / "frozen"
FROZEN_VALID_CSV = FROZEN_DIR / "ames_validation_v1.csv"    # s2:56 · s4:50 · s5:53
FROZEN_VALID_SHA = FROZEN_DIR / "ames_validation_v1.sha256"  # s4:51

CACHE_DIR = BASE / "cache"          # .gitignore:32 가 통째로 막는 폴더
TDC_CACHE_DEFAULT = CACHE_DIR / "tdc"

MODEL_DIR = BASE / "models"
PUBLIC_PKL = MODEL_DIR / "ames_ecfp_rf.pkl"          # 공개 피클 — 읽기만 한다
RESTORED_PKL = MODEL_DIR / "ames_ecfp_rf_restored.pkl"  # 복원 모델 — 여기에만 쓴다

# ── 종료코드 ─────────────────────────────────────────────────────────
EXIT_OK = 0
EXIT_INPUT = 1
EXIT_JOIN = 2
EXIT_MISMATCH = 3
EXIT_SKIPPED = 4        # 복원은 됐지만 대조를 건너뜀 (0 과 구분한다)

# ── 매니페스트의 헤더 (파일을 직접 열어 확인함, 261202) ──────────────
#    inchikey14,inchikey,label,split   — 네 열, 이 순서
#    label 은 0/1 정수, split 은 train/validation 문자열
MANIFEST_COLUMNS = ("inchikey14", "inchikey", "label", "split")

# ── 논문·문서가 말하는 기대값 (data/README.md:18-20, 56-59) ──────────
EXPECT_MANIFEST_ROWS = 6597
EXPECT_TRAIN = 5309
EXPECT_VALID = 1288
EXPECT_TRAIN_POS = 2999
EXPECT_TRAIN_NEG = 2310
EXPECT_VALID_POS = 588
EXPECT_VALID_NEG = 700
EXPECT_CLEAN_ROWS = 6636          # 표준화·중복제거·상충제외 직후 (data/README.md:56)
EXPECT_SOURCE_ROWS = 7278         # 원자료 행 수 (data/README.md:52)

# ── 복원 CSV 의 기준 SHA-256 ──────────────────────────────────────────
# 열 이름·순서·인코딩(utf-8-sig)·행 순서가 s1 과 같으므로, 원본 CSV 의 해시를
# 알면 **학습 전에** 복원이 정확한지 판정할 수 있다. 특히 「TDC get_data() 의
# 행 순서 ≠ s1 이 읽은 파일의 행 순서」 문제를 모델을 만들기 전에 잡아낸다.
#
# # 확인 필요: 두 값은 아직 비어 있다. **저자가 원본 CSV 로 한 번 찍어
#   data/README.md 에 적어야 하는 값**이다. 비어 있으면 스크립트는 계산한 해시를
#   찍기만 하고 판정하지 않는다.
#
# 주의: 해시는 플랫폼에 민감하다. pandas to_csv 는 파일 경로에 쓸 때 줄끝을
#   os.linesep 으로 쓰므로, Windows 에서 만든 CSV 와 Linux 에서 만든 CSV 는
#   내용이 같아도 해시가 다르다. 기준값을 적을 때 어느 OS 에서 찍었는지 함께
#   적어야 한다.
EXPECT_SHA256_TRAIN: str | None = None
EXPECT_SHA256_VALID: str | None = None

# ── 모델 조건 (s1:69-70 = s1:587) ────────────────────────────────────
RF_TREES = 100
RF_SEED = 0

# ── 지문 조건 (p63:147-148, p63:168-170) ─────────────────────────────
FP_RADIUS = 2
FP_BITS = 2048

# 확률 비교 허용오차. 같은 숲이면 predict_proba 는 비트 단위로 같아야 한다.
# 0 으로 두면 플랫폼 간 부동소수점 차이에도 실패하므로, «사실상 0» 만 통과시킨다.
PROB_TOL = 1e-12

BAR = "=" * 74
_log_lines: list[str] = []


def say(msg: str = "") -> None:
    print(msg)
    _log_lines.append(msg)


def _rel(path: Path) -> str:
    """리포트에 적을 경로. 논문자료가 저장소 밖이면 전체 경로를 적는다."""
    try:
        return str(path.relative_to(BASE))
    except ValueError:
        return str(path)


def sha256_of(path: Path) -> str:
    """s1:306-311 과 같다."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gitignore_warning() -> None:
    """data/ 에 구조·라벨을 쓸 때마다 띄우는 경고. (본문 머리말과 같은 내용)"""
    say()
    say("      ⚠️ 공개 주의 — 위 data/ 파일에는 Ames 구조와 라벨이 들어 있습니다.")
    say("         .gitignore:22-26 의 보호는 논문자료/ 에만 걸려 있고, :41-42 의")
    say("         `data/CID*`·`data/*/` 는 data/ 에 평평하게 놓인 파일을 막지 못합니다.")
    say("         저장소에 올리기 전에 .gitignore 에 아래 네 줄을 더하십시오:")
    say("             data/ames.csv")
    say("             data/ames.tab")
    say("             data/ames_train.csv")
    say("             data/ames_validation.csv")
    say("         `data/ames*` 로 쓰면 안 됩니다 — 공개해야 하는")
    say("         data/ames_split_manifest.csv 까지 막힙니다.")
    say("         (data/frozen/ 은 .gitignore:42 의 `data/*/` 가 이미 막습니다)")
    say()


# ─────────────────────────────────────────────────────────────────────
# s1 에서 글자 그대로 가져온 부분 — 조금이라도 다르면 InChIKey14 가 안 맞는다
# ─────────────────────────────────────────────────────────────────────

# s1:83-84
SMILES_HINTS = ("smiles", "canonical_smiles", "drug", "structure", "mol")
LABEL_HINTS = ("y", "label", "activity", "ames", "mutagen", "class", "outcome", "target")

# s1:86-89
POSITIVE_WORDS = {"1", "1.0", "pos", "positive", "mutagen", "mutagenic", "active",
                  "yes", "true", "p", "+"}
NEGATIVE_WORDS = {"0", "0.0", "neg", "negative", "nonmutagen", "non-mutagen",
                  "nonmutagenic", "inactive", "no", "false", "n", "-"}


def read_table(path: Path):
    """s1:123-136 과 같다. csv / tab / tsv / xlsx 를 구분자 추정으로 읽는다."""
    import pandas as pd

    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm"):
        return pd.read_excel(path)
    for sep in ("\t", ",", ";"):
        try:
            df = pd.read_csv(path, sep=sep, engine="python")
            if df.shape[1] >= 2:
                return df
        except Exception:  # noqa: BLE001, S110
            continue
    raise SystemExit(f"[오류] 파일을 읽을 수 없습니다: {path.name}")


def pick_column(columns: list[str], hints: tuple[str, ...]) -> str | None:
    """s1:139-149 과 같다. 완전 일치를 먼저, 그 다음 부분 일치."""
    lowered = {c: str(c).strip().lower() for c in columns}
    for hint in hints:
        for col, low in lowered.items():
            if low == hint:
                return col
    for hint in hints:
        for col, low in lowered.items():
            if hint in low:
                return col
    return None


def normalize_label(value) -> int | None:
    """s1:152-170 과 같다. 라벨을 1/0 으로. 해석 불가면 None(= 그 행을 버린다)."""
    import pandas as pd

    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip().lower()
    if text in POSITIVE_WORDS:
        return 1
    if text in NEGATIVE_WORDS:
        return 0
    try:
        num = float(text)
    except ValueError:
        return None
    if num == 1:
        return 1
    if num == 0:
        return 0
    return None


_STD_CACHE: dict[str, object] = {}


def _standardizers():
    """s1:177-186 과 같다. rdMolStandardize 도구를 한 번만 만들어 재사용한다."""
    if "ready" not in _STD_CACHE:
        from rdkit.Chem.MolStandardize import rdMolStandardize

        _STD_CACHE["lfc"] = rdMolStandardize.LargestFragmentChooser()
        _STD_CACHE["unc"] = rdMolStandardize.Uncharger()
        _STD_CACHE["taut"] = rdMolStandardize.TautomerEnumerator()
        _STD_CACHE["ready"] = True
    return _STD_CACHE["lfc"], _STD_CACHE["unc"], _STD_CACHE["taut"]


def standardize_mol(mol):
    """s1:189-201 과 같다. 염 제거 → 전하 중화 → 호변이성체 정규화. 실패하면 None.

    p74_structure_standardize.py 의 standardize_mol 과도 글자 그대로 같다
    (p74 docstring 이 «s1 의 standardize_mol 과 동일해야 한다» 고 못박아 두었다).
    여기서 p74 를 import 하지 않고 같은 코드를 둔 이유는, 이 스크립트가
    저장소 밖에서도(심사자가 파일 하나만 꺼내 두더라도) 같은 결과를 내게 하려는
    것이다. 두 구현이 갈라지면 안 되므로, p74 가 바뀌면 여기도 함께 바꿔야 한다.
    """
    from rdkit import Chem

    lfc, unc, taut = _standardizers()
    try:
        m = lfc.choose(mol)
        m = unc.uncharge(m)
        m = taut.Canonicalize(m)
        Chem.SanitizeMol(m)
        return m
    except Exception:  # noqa: BLE001
        return None


def skeleton_key(inchikey: str) -> str:
    """s1:204-206 과 같다. InChIKey 앞 14자 = 연결성(골격) 블록."""
    return str(inchikey or "")[:14]


def _load_featurizer():
    """지문 생성기. s1 은 `import p63_deepchem_predictor as dp` 로 썼다(s1:484).

    저장소 안에서 돌리면 p63 을 그대로 import 한다 — 그래야 s1 과 **같은 함수**다.
    import 가 안 되면 p63:168-170 과 같은 인자로 만든 대체 구현을 쓴다.

    `useChirality` 는 s1:14 · s1:495 의 주석에만 나오고, 실제 호출부
    (p63:168-170 `GetMorganGenerator(radius=FP_RADIUS, fpSize=FP_BITS)`)는
    인자를 넘기지 않는다. 즉 **RDKit 기본값(False)에 의존**한다. 대체 구현도
    같은 이유로 인자를 넘기지 않는다.
    """
    if str(BASE) not in sys.path:
        sys.path.insert(0, str(BASE))
    try:
        import p63_deepchem_predictor as dp  # noqa: PLC0415

        if (dp.FP_RADIUS, dp.FP_BITS) != (FP_RADIUS, FP_BITS):
            raise RuntimeError(
                f"p63 의 지문 조건이 이 스크립트와 다릅니다: "
                f"radius={dp.FP_RADIUS} bits={dp.FP_BITS}"
            )
        return dp.featurize_smiles_one, "p63_deepchem_predictor.featurize_smiles_one"
    except Exception as exc:  # noqa: BLE001
        say(f"      (p63 을 import 하지 못했습니다: {exc})")
        say("      → 같은 인자의 대체 구현을 씁니다 (p63:168-170 과 동일).")

        import numpy as np
        from rdkit import Chem
        from rdkit.Chem import rdFingerprintGenerator

        gen = rdFingerprintGenerator.GetMorganGenerator(
            radius=FP_RADIUS, fpSize=FP_BITS
        )

        def featurize_one(smiles: str):
            if not smiles or not str(smiles).strip():
                return None
            mol = Chem.MolFromSmiles(str(smiles).strip())
            if mol is None:
                return None
            try:
                arr = gen.GetFingerprintAsNumPy(mol)
            except AttributeError:  # 구버전 RDKit 대비 (p63:184-189)
                from rdkit import DataStructs

                bv = gen.GetFingerprint(mol)
                arr = np.zeros((FP_BITS,), dtype=np.uint8)
                DataStructs.ConvertToNumpyArray(bv, arr)
            arr = np.asarray(arr, dtype=float).ravel()
            if arr.size != FP_BITS:
                return None
            return arr

        return featurize_one, "s27 내장 대체 구현 (p63 과 같은 인자)"


# ─────────────────────────────────────────────────────────────────────
# 원자료 받기
# ─────────────────────────────────────────────────────────────────────
def load_source_frame(explicit: str | None, tdc_path: Path):
    """TDC AMES 원자료를 프레임으로 돌려준다. (프레임, 출처 설명)

    `--input` 을 주면 그 파일을 읽는다(네트워크 불필요).
    주지 않으면 TDC 로더로 내려받는다 — **여기서 네트워크를 쓴다**
    (data/README.md:26-31 이 안내하는 경로와 같다).

    캐시 폴더 기본값은 `cache/tdc` 다. **`data/` 를 쓰지 않는다** — 내려받은
    원자료는 구조와 라벨이고, .gitignore 는 `data/` 에 평평하게 놓인 파일을
    막지 못한다(머리말 「공개 주의」 참조). `cache/` 는 .gitignore:32 가 통째로
    막는다.
    """
    if explicit:
        p = Path(explicit)
        if not p.is_absolute():
            p = (BASE / p).resolve()
        if not p.exists():
            raise SystemExit(f"[오류] 파일을 찾을 수 없습니다: {p}")
        return read_table(p), f"로컬 파일 {_rel(p)}"

    try:
        from tdc.single_pred import Tox  # noqa: PLC0415
    except ImportError:
        raise SystemExit(
            "[오류] PyTDC 가 없어 TDC AMES 원자료를 받을 수 없습니다.\n"
            "       PyTDC 는 이 단계에서만 쓰는 선택 의존입니다:\n"
            "         pip install PyTDC\n"
            "       또는 이미 받아 둔 파일을 직접 주십시오(PyTDC 없이 돌아갑니다):\n"
            "         python s27_restore_split_from_manifest.py --input <파일경로>"
        ) from None

    tdc_path.mkdir(parents=True, exist_ok=True)
    # data/README.md:28-31 과 같은 호출. path 를 주어 cache/tdc 에 캐시한다.
    data = Tox(name="AMES", path=str(tdc_path))
    df = data.get_data()      # 열: Drug_ID, Drug, Y
    return df, f"TDC 로더 (Tox name='AMES', 캐시 {_rel(tdc_path)})"


# ─────────────────────────────────────────────────────────────────────
# 1~2 단계: 표준화·중복제거 (s1:388-422 재현)
# ─────────────────────────────────────────────────────────────────────
def build_clean_frame(df, smi_col: str, lab_col: str):
    """s1:388-422 와 같은 처리로 `clean` 프레임을 만든다.

    s1 과 반드시 같아야 하는 점
      · 중복은 **첫 등장 행을 남긴다** (s1:408-414 `if key in records: ... continue`)
      · 라벨이 상충하는 골격은 **대표행까지 통째로 제외** (s1:418-420)
      · 행 순서는 **원자료 등장 순서** — RandomForest 가 행 순서에 의존하므로
        이 순서가 곧 학습셋 순서가 된다 (머리말 「행 순서」 참조)
    """
    import pandas as pd
    from rdkit import Chem

    records: dict[str, dict] = {}
    bad_struct = bad_label = std_failed = 0
    dup_concordant = 0
    dup_conflict_rows = 0

    for _, row in df.iterrows():
        label = normalize_label(row[lab_col])
        if label is None:
            bad_label += 1
            continue
        mol = Chem.MolFromSmiles(str(row[smi_col]).strip())
        if mol is None:
            bad_struct += 1
            continue
        std = standardize_mol(mol)
        if std is None:
            std_failed += 1
            std = mol  # s1:398 과 같은 처리 — 표준화 실패 시 원본 구조로 진행

        full_key = Chem.MolToInchiKey(std)       # s1:400-402
        key = skeleton_key(full_key)
        canon = Chem.MolToSmiles(std)

        if key in records:
            if records[key]["label"] != label:
                records[key]["conflict"] = True
                dup_conflict_rows += 1
            else:
                dup_concordant += 1
            continue
        records[key] = {"skeleton_key": key, "inchikey": full_key, "smiles": canon,
                        "label": label, "conflict": False}

    conflicts = [k for k, v in records.items() if v["conflict"]]
    for k in conflicts:
        del records[k]

    clean = pd.DataFrame(list(records.values()))[
        ["skeleton_key", "inchikey", "smiles", "label"]
    ]
    stats = {
        "bad_struct": bad_struct,
        "bad_label": bad_label,
        "std_failed": std_failed,
        "dup_concordant": dup_concordant,
        "dup_conflict_rows": dup_conflict_rows,
        "n_conflict_scaffolds": len(conflicts),
    }
    return clean, stats


# ─────────────────────────────────────────────────────────────────────
# 학습·예측 도우미
# ─────────────────────────────────────────────────────────────────────
def featurize_frame(frame, featurize_one):
    """s1:575-582 와 같다. (X, 살아남은 행 위치)."""
    import numpy as np

    X, keep = [], []
    for i, smi in enumerate(frame["smiles"]):
        f = featurize_one(smi)
        if f is not None:
            X.append(f)
            keep.append(i)
    if not X:
        raise SystemExit("[오류] 지문을 하나도 만들지 못했습니다. RDKit 설치를 확인하십시오.")
    return np.vstack(X), keep


def positive_probability(model, X):
    """양성(1) 확률. s1:635-636 과 같이 classes_ 에서 열 위치를 찾는다."""
    pos_idx = list(model.classes_).index(1)
    return model.predict_proba(X)[:, pos_idx]


def load_public_model(path: Path):
    """공개 피클을 읽는다. (모델, 메타). p63:338-345 와 같은 형태를 받아들인다."""
    with open(path, "rb") as fh:
        payload = pickle.load(fh)  # noqa: S301 — 저장소가 만든 자기 산출물
    if isinstance(payload, dict) and "model" in payload:
        return payload["model"], dict(payload.get("meta", {}) or {})
    return payload, {}


def compare_forests(a, b) -> tuple[bool, str]:
    """두 RandomForest 의 나무를 대조한다. (같은가, 설명)

    분기 변수·임계값·잎 값(`tree_.value`)을 본다. **보조 증거**다 — 예측 대조를
    대신하지 않는다. 노드 수나 자료구조가 scikit-learn 버전에 따라 달라질 수
    있어, 이 결과로 실패 판정은 하지 않는다(보고만 한다).
    """
    try:
        import numpy as np

        ea, eb = list(getattr(a, "estimators_", [])), list(getattr(b, "estimators_", []))
        if not ea or not eb:
            return False, "나무를 읽을 수 없습니다"
        if len(ea) != len(eb):
            return False, f"나무 수가 다릅니다 ({len(ea)} 대 {len(eb)})"
        for i, (ta, tb) in enumerate(zip(ea, eb)):
            fa, fb = ta.tree_.feature, tb.tree_.feature
            if fa.shape != fb.shape or not np.array_equal(fa, fb):
                return False, f"{i + 1}번째 나무의 분기 변수가 다릅니다"
            if not np.array_equal(ta.tree_.threshold, tb.tree_.threshold):
                return False, f"{i + 1}번째 나무의 분기 임계값이 다릅니다"
            va, vb = ta.tree_.value, tb.tree_.value
            if va.shape != vb.shape or not np.array_equal(va, vb):
                return False, f"{i + 1}번째 나무의 잎 값이 다릅니다"
        return True, (f"나무 {len(ea)}개의 분기 변수·임계값·잎 값이 전부 같습니다"
                      " (보조 증거)")
    except Exception as exc:  # noqa: BLE001
        return False, f"대조 중 오류: {exc}"


# ─────────────────────────────────────────────────────────────────────
# 메인
# ─────────────────────────────────────────────────────────────────────
def run() -> int:
    parser = argparse.ArgumentParser(
        description="공개 매니페스트로 Layer C 분할·모델을 되살리고 공개 피클과 대조한다",
        add_help=True,
    )
    parser.add_argument("--input", default=None,
                        help="이미 받아 둔 TDC AMES 원자료 파일 (주면 네트워크 불필요)")
    parser.add_argument("--tdc-path", default=None,
                        help="TDC 로더가 원자료를 캐시할 폴더 (기본: cache/tdc)")
    parser.add_argument("--row-order", choices=("source", "manifest"), default="source",
                        help="복원 학습셋의 행 순서. 기본 source = 원자료 등장 순서(s1 과 같음)")
    parser.add_argument("--no-verify", action="store_true",
                        help="공개 피클과의 대조를 건너뛴다 (종료코드 4)")
    args = parser.parse_args()

    say(BAR)
    say("  PRIME-DS  s27 — 공개 매니페스트로 Layer C 분할·모델 되살리기 및 전건 대조")
    say(BAR)
    say()
    say("  전제 — data/ames_split_manifest.csv 는 data/README.md:56-59 의 모든 단계가")
    say("         이미 반영된 **최종 분할**이다. 그래서 Layer A 실측 DB 없이도 복원된다.")
    say("  주의 — s1_setup_layer_c_ames.py 는 다시 돌리지 않는다(README.md:131).")
    say("         이 스크립트는 새 분할을 뽑지 않고, 공개된 분할을 되살리기만 한다.")
    say("  범위 — 되살아나는 것은 분할과 **Layer C 한 계층**이다. Layer A 실측 DB·")
    say("         적용범위 캐시는 별개다(논문 전체의 재현이 아니다).")
    say()

    try:
        import numpy as np
        import pandas as pd
        from rdkit import RDLogger
        from sklearn.ensemble import RandomForestClassifier
    except ImportError as exc:
        say(f"[오류] 라이브러리 없음: {exc}")
        say("       pip install rdkit scikit-learn pandas numpy")
        return EXIT_INPUT

    RDLogger.DisableLog("rdApp.*")

    import sklearn

    say(f"  환경 — scikit-learn {sklearn.__version__} · numpy {np.__version__} "
        f"· pandas {pd.__version__}")
    say("         배포/requirements-dist.txt 는 scikit-learn==1.9.0 · rdkit==2026.3.6 에")
    say("         못을 박아 두었습니다. 버전이 다르면 아래 대조가 실패할 수 있습니다.")
    say()

    # --- 1. 매니페스트 ------------------------------------------------
    say("[1/6] 공개 매니페스트 읽기")
    if not MANIFEST_CSV.exists():
        say(f"[오류] 매니페스트가 없습니다: {_rel(MANIFEST_CSV)}")
        say("       이 파일은 저장소 data/ 안의 공개 파일입니다(논문자료 폴더가 아닙니다).")
        return EXIT_INPUT
    man = pd.read_csv(MANIFEST_CSV)
    # 열 검사 — 없으면 무엇이 있는지 찍고 멈춘다
    need_cols = set(MANIFEST_COLUMNS)
    missing = need_cols - set(man.columns)
    if missing:
        say(f"[오류] 매니페스트에 없는 열: {sorted(missing)}")
        say(f"       있는 열: {list(man.columns)}")
        say(f"       기대하는 헤더: {','.join(MANIFEST_COLUMNS)}")
        return EXIT_INPUT
    if list(man.columns) != list(MANIFEST_COLUMNS):
        # 이름은 다 있으나 순서가 다르다 — 읽기에는 지장이 없어 경고만 한다
        say(f"      ⚠️ 열 순서가 다릅니다: {list(man.columns)} "
            f"(기대 {list(MANIFEST_COLUMNS)}) — 이름으로 읽으므로 그대로 진행합니다.")

    # 값 형식 검사 — label 은 0/1 정수, split 은 train/validation 문자열
    bad_label_vals = sorted(set(man["label"].tolist()) - {0, 1})
    if bad_label_vals:
        say(f"[오류] label 에 0/1 이 아닌 값이 있습니다: {bad_label_vals[:10]}")
        return EXIT_INPUT
    bad_split_vals = sorted(set(man["split"].astype(str)) - {"train", "validation"})
    if bad_split_vals:
        say(f"[오류] split 에 train/validation 이 아닌 값이 있습니다: {bad_split_vals[:10]}")
        return EXIT_INPUT

    man["inchikey14"] = man["inchikey14"].astype(str)
    man["label"] = man["label"].astype(int)
    man["split"] = man["split"].astype(str)
    say(f"      {_rel(MANIFEST_CSV)} — {len(man):,}행 "
        f"(기대 {EXPECT_MANIFEST_ROWS:,}행)")
    n_dup_keys = int(man["inchikey14"].duplicated().sum())
    say(f"      inchikey14 중복 {n_dup_keys}건 (0이어야 합니다 — data/README.md:22)")
    if n_dup_keys:
        say("[오류] 매니페스트 안에서 inchikey14 가 중복됩니다. 파일을 확인하십시오.")
        return EXIT_INPUT

    man_train = man[man["split"] == "train"]
    man_valid = man[man["split"] == "validation"]
    tr_pos = int((man_train["label"] == 1).sum())
    tr_neg = int((man_train["label"] == 0).sum())
    va_pos = int((man_valid["label"] == 1).sum())
    va_neg = int((man_valid["label"] == 0).sum())
    say(f"      train {len(man_train):,}건 (양성 {tr_pos:,} / 음성 {tr_neg:,})")
    say(f"      validation {len(man_valid):,}건 (양성 {va_pos:,} / 음성 {va_neg:,})")

    # 행 수·분할 건수 대조 — **다르면 멈춘다.**
    # 매니페스트가 바뀌면 복원 결과가 논문과 달라지므로, 조용히 진행하지 않는다
    # (문서값은 data/README.md:18-20).
    count_checks = [
        ("전체 행 수", len(man), EXPECT_MANIFEST_ROWS),
        ("train 건수", len(man_train), EXPECT_TRAIN),
        ("validation 건수", len(man_valid), EXPECT_VALID),
        ("train 양성", tr_pos, EXPECT_TRAIN_POS),
        ("train 음성", tr_neg, EXPECT_TRAIN_NEG),
        ("validation 양성", va_pos, EXPECT_VALID_POS),
        ("validation 음성", va_neg, EXPECT_VALID_NEG),
    ]
    count_bad = [(name, got, want) for name, got, want in count_checks if got != want]
    if count_bad:
        say()
        say("[오류] 매니페스트의 건수가 문서값과 다릅니다 — 멈춥니다.")
        say("       (data/README.md:18-20. 매니페스트가 바뀌면 복원 결과가 논문과")
        say("        달라지므로 그대로 진행하지 않습니다.)")
        for name, got, want in count_bad:
            say(f"         · {name}: 읽은 값 {got:,} / 문서값 {want:,}")
        return EXIT_INPUT
    say("      건수 대조 통과 — 6,597 = train 5,309 + validation 1,288, "
        "양성·음성까지 문서값과 같습니다.")
    say()

    # --- 2. 원자료 받기·표준화 ---------------------------------------
    say("[2/6] TDC AMES 원자료 받기 및 표준화  ← 네트워크가 필요한 단계")
    tdc_path = Path(args.tdc_path) if args.tdc_path else TDC_CACHE_DEFAULT
    if not tdc_path.is_absolute():
        tdc_path = (BASE / tdc_path).resolve()
    src_df, src_desc = load_source_frame(args.input, tdc_path)
    say(f"      출처: {src_desc}")
    say(f"      원본 행 수: {len(src_df):,}  (문서값 {EXPECT_SOURCE_ROWS:,})  "
        f"열: {list(src_df.columns)[:8]}")
    if len(src_df) != EXPECT_SOURCE_ROWS:
        say("      ⚠️ 원본 행 수가 문서값과 다릅니다. 상위 데이터셋이 갱신되었을 수 있습니다.")

    smi_col = pick_column(list(src_df.columns), SMILES_HINTS)
    lab_col = pick_column([c for c in src_df.columns if c != smi_col], LABEL_HINTS)
    if smi_col is None or lab_col is None:
        say(f"[오류] 구조/라벨 열을 찾지 못했습니다. 열 목록: {list(src_df.columns)}")
        return EXIT_INPUT
    say(f"      구조 열: '{smi_col}'   라벨 열: '{lab_col}'   (s1:367-368 과 같은 선택 규칙)")
    say("      표준화: 염 제거 → 전하 중화 → 호변이성체 정규화 → InChIKey14 중복제거")
    say("      ※ TautomerEnumerator.Canonicalize 가 느립니다. 수 분 걸립니다.")

    clean, stats = build_clean_frame(src_df, smi_col, lab_col)
    say(f"      구조 오류 제외 {stats['bad_struct']:,}건 · "
        f"라벨 불명 제외 {stats['bad_label']:,}건 · "
        f"표준화 실패(원본 사용) {stats['std_failed']:,}건")
    say(f"      라벨 동일 중복 흡수 {stats['dup_concordant']:,}건 (InChIKey14 기준)")
    say(f"      라벨 상충 골격 제외 {stats['n_conflict_scaffolds']:,}개 "
        f"(중복행 {stats['dup_conflict_rows']:,}행 포함)")
    say(f"      → 표준화·중복제거 후 {len(clean):,}건  "
        f"(문서값 {EXPECT_CLEAN_ROWS:,} — data/README.md:56)")
    if len(clean) != EXPECT_CLEAN_ROWS:
        say("      ⚠️ 문서값과 다릅니다. RDKit 버전이 다르면 호변이성체 정규화 결과가")
        say("         달라질 수 있습니다(rdkit==2026.3.6). 아래 조인 결과를 보십시오.")
    say()

    # --- 3. 조인 -----------------------------------------------------
    say("[3/6] 매니페스트와 inchikey14 로 조인")
    clean = clean.rename(columns={"skeleton_key": "inchikey14_calc"})
    clean["inchikey14_calc"] = clean["inchikey14_calc"].astype(str)
    clean["_src_pos"] = range(len(clean))      # 원자료 등장 순서를 보존한다

    by_key = {k: i for i, k in enumerate(clean["inchikey14_calc"])}
    missing_keys = [k for k in man["inchikey14"] if k not in by_key]
    say(f"      매니페스트 {len(man):,}행 중 원자료에서 찾은 것 "
        f"{len(man) - len(missing_keys):,}행 · 못 찾은 것 {len(missing_keys):,}행")
    if missing_keys:
        say()
        say(f"[오류] 조인 실패 {len(missing_keys):,}건 — 조용히 넘어가지 않고 멈춥니다.")
        say("       매니페스트에 있는 화합물을 원자료에서 되살리지 못했습니다.")
        say("       먼저 의심할 것: RDKit 버전(호변이성체 정규화 결과가 달라짐),")
        say("       상위 TDC 데이터셋의 갱신, --input 으로 준 파일이 AMES 가 아닐 가능성.")
        say("       못 찾은 inchikey14 (최대 20건):")
        for k in missing_keys[:20]:
            lab = int(man.loc[man["inchikey14"] == k, "label"].iloc[0])
            say(f"         · {k}   (매니페스트 라벨 {lab})")
        if len(missing_keys) > 20:
            say(f"         ... 외 {len(missing_keys) - 20:,}건")
        return EXIT_JOIN

    merged = man.merge(
        clean, left_on="inchikey14", right_on="inchikey14_calc",
        how="inner", suffixes=("_man", "_calc"),
    )
    if len(merged) != len(man):
        say(f"[오류] 조인 결과 행 수가 다릅니다: {len(merged):,} ≠ {len(man):,}")
        return EXIT_JOIN

    label_bad = merged[merged["label_man"] != merged["label_calc"]]
    say(f"      라벨 불일치 {len(label_bad):,}건 (0이어야 합니다)")
    if len(label_bad):
        say()
        say(f"[오류] 라벨이 매니페스트와 다른 화합물이 {len(label_bad):,}건 있습니다 — 멈춥니다.")
        for _, r in label_bad.head(20).iterrows():
            say(f"         · {r['inchikey14']}  매니페스트 {int(r['label_man'])} / "
                f"원자료 {int(r['label_calc'])}   {str(r['smiles'])[:48]}")
        if len(label_bad) > 20:
            say(f"         ... 외 {len(label_bad) - 20:,}건")
        return EXIT_JOIN

    ikey_bad = int((merged["inchikey_man"].astype(str)
                    != merged["inchikey_calc"].astype(str)).sum())
    say(f"      전체 InChIKey 불일치 {ikey_bad:,}건 "
        f"(연결성은 같고 입체층만 다른 경우가 있을 수 있어 참고값입니다)")
    say(f"      매니페스트에 없는 화합물(중복제거·상충제외로 빠진 것) "
        f"{len(clean) - len(man):,}건")
    say()

    # --- 4. 복원된 분할 저장 ------------------------------------------
    say("[4/6] 복원된 분할 저장 — s1 과 같은 네 자리 + 동결본")
    if args.row_order == "source":
        merged = merged.sort_values("_src_pos", kind="mergesort")
        say("      행 순서: 원자료 등장 순서 (s1:250-251 과 같음 — 기본값)")
    else:
        say("      행 순서: 매니페스트 순서 (--row-order manifest — 원인 가리기용)")

    out = merged.rename(columns={"label_man": "label",
                                 "inchikey_calc": "inchikey"})
    out = out[["inchikey14", "inchikey", "smiles", "label", "split"]].copy()
    # s1 이 쓴 열 이름과 같게 맞춘다 (s1:415 → skeleton_key, inchikey, smiles, label)
    out = out.rename(columns={"inchikey14": "skeleton_key"})

    train_df = out[out["split"] == "train"].drop(columns=["split"]).reset_index(drop=True)
    valid_df = out[out["split"] == "validation"].drop(columns=["split"]).reset_index(drop=True)
    valid_df["excluded_reason"] = ""      # s1:714-715 가 만들어 두는 열

    say(f"      학습셋 {len(train_df):,}건 (기대 {EXPECT_TRAIN:,}) · "
        f"양성 {int((train_df['label'] == 1).sum()):,} "
        f"(기대 {EXPECT_TRAIN_POS:,}) / 음성 {int((train_df['label'] == 0).sum()):,} "
        f"(기대 {EXPECT_TRAIN_NEG:,})")
    say(f"      검증셋 {len(valid_df):,}건 (기대 {EXPECT_VALID:,}) · "
        f"양성 {int((valid_df['label'] == 1).sum()):,} "
        f"(기대 {EXPECT_VALID_POS:,}) / 음성 {int((valid_df['label'] == 0).sum()):,} "
        f"(기대 {EXPECT_VALID_NEG:,})")
    if len(train_df) != EXPECT_TRAIN or len(valid_df) != EXPECT_VALID:
        say("[오류] 복원 건수가 기대와 다릅니다 — 멈춥니다.")
        return EXIT_JOIN

    # 네 자리에 같은 열·같은 인코딩으로 쓴다 (s1:716-717 과 같은 인자)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    writes = [(OUT_TRAIN, train_df), (DATA_TRAIN, train_df),
              (OUT_VALID, valid_df), (DATA_VALID, valid_df)]
    say()
    say("      쓴 파일 (경로 · SHA-256)")
    for path, frame in writes:
        frame.to_csv(path, index=False, encoding="utf-8-sig")
        say(f"        · {_rel(path)}")
        say(f"          {sha256_of(path)}")
    say(f"      ※ 논문자료/01_데이터셋 은 s11:79-80 · s12:50 · p73:43 이,")
    say(f"        data/ 는 s2:54 · s4:52 · s5:52 가 읽는 자리입니다.")
    gitignore_warning()

    # 기준 해시 대조 — 있으면 **학습 전에** 복원 정확성을 판정한다
    sha_train = sha256_of(DATA_TRAIN)
    sha_valid = sha256_of(DATA_VALID)
    if EXPECT_SHA256_TRAIN or EXPECT_SHA256_VALID:
        say("      기준 SHA-256 대조")
        sha_bad = []
        for name, got, want in (("ames_train.csv", sha_train, EXPECT_SHA256_TRAIN),
                                ("ames_validation.csv", sha_valid, EXPECT_SHA256_VALID)):
            if not want:
                say(f"        · {name}: 기준값이 비어 있어 건너뜁니다")
                continue
            mark = "일치" if got == want else "불일치"
            say(f"        · {name}: {mark}")
            if got != want:
                say(f"          계산 {got}")
                say(f"          기준 {want}")
                sha_bad.append(name)
        if sha_bad:
            say()
            say("      ⚠️ 기준 해시와 다릅니다. **학습 전에 잡힌 신호입니다.**")
            say("         내용은 같고 줄끝만 다를 수 있습니다 — pandas to_csv 는 파일")
            say("         경로에 쓸 때 줄끝을 os.linesep 으로 씁니다. 기준값을 찍은 OS")
            say("         와 지금 OS 가 다르면 내용이 같아도 해시가 다릅니다.")
            say("         그 경우가 아니라면 `--row-order manifest` 로 한 번 더 돌려")
            say("         학습 행 순서가 원인인지 가려 보십시오.")
            say("         (대조는 계속 진행합니다 — 판정은 6단계가 합니다.)")
    else:
        say("      기준 SHA-256 이 스크립트에 비어 있어 대조하지 않았습니다.")
        say("      # 확인 필요: 저자가 원본 CSV 로 한 번 찍어 data/README.md 에 적고,")
        say("        EXPECT_SHA256_TRAIN·EXPECT_SHA256_VALID 에 넣으면, 이 자리에서")
        say("        **학습 전에** 복원 정확성을 판정할 수 있습니다(어느 OS 에서 찍었는지")
        say("        함께 적어야 합니다).")
    say()

    # 동결본 — 있으면 덮어쓰지 않고 대조만 한다 (s1:722-730 은 덮어썼다)
    FROZEN_DIR.mkdir(parents=True, exist_ok=True)
    if FROZEN_VALID_CSV.exists():
        frozen_sha = sha256_of(FROZEN_VALID_CSV)
        say(f"      동결본이 이미 있습니다: {_rel(FROZEN_VALID_CSV)}")
        say(f"        기존 {frozen_sha}")
        say(f"        복원 {sha_valid}")
        if frozen_sha == sha_valid:
            say("        → 바이트까지 같습니다. 덮어쓰지 않습니다.")
        else:
            # 줄끝 차이와 내용 차이를 구분한다
            same_content = False
            try:
                a = pd.read_csv(FROZEN_VALID_CSV, encoding="utf-8-sig")
                b = pd.read_csv(DATA_VALID, encoding="utf-8-sig")
                same_content = a.equals(b)
            except Exception as exc:  # noqa: BLE001
                say(f"        (동결본을 읽어 비교하지 못했습니다: {exc})")
            if same_content:
                say("        → 바이트는 다르지만 **내용은 같습니다**(줄끝·인코딩 차이).")
                say("          덮어쓰지 않습니다.")
            else:
                say()
                say("[오류] 기존 동결본과 **내용이 다릅니다** — 멈춥니다.")
                say("       동결본은 논문의 external validation set 입니다. 복원 결과가")
                say("       그와 다르면 복원이 틀렸거나 동결본이 다른 판입니다.")
                say("       s4_recheck_validation_set.py 가 읽는 파일이므로 덮어쓰지")
                say("       않았습니다. 어느 쪽이 맞는지 확인하십시오.")
                return EXIT_JOIN
    else:
        valid_df.to_csv(FROZEN_VALID_CSV, index=False, encoding="utf-8-sig")
        digest = sha256_of(FROZEN_VALID_CSV)
        # s1:733-740 과 같은 형식. split_mode 는 매니페스트가 담고 있는 분할 방식이다
        FROZEN_VALID_SHA.write_text(
            f"{digest}  {FROZEN_VALID_CSV.name}\n"
            f"n_rows={len(valid_df)}\n"
            f"n_positive={int((valid_df['label'] == 1).sum())}\n"
            f"n_negative={int((valid_df['label'] == 0).sum())}\n"
            f"split_mode=scaffold\n",
            encoding="utf-8",
        )
        try:  # s1:741-744 와 같이 읽기 전용으로 잠근다
            FROZEN_VALID_CSV.chmod(0o444)
        except Exception:  # noqa: BLE001
            pass
        say(f"      동결본을 새로 만들었습니다: {_rel(FROZEN_VALID_CSV)}")
        say(f"        {digest}")
        say(f"      해시 파일: {_rel(FROZEN_VALID_SHA)}  (s1:733-740 과 같은 형식)")
        say("      ※ 이 파일은 논문의 동결본과 같아야 합니다. 저자가 가진 원본")
        say("        ames_validation_v1.sha256 와 위 해시를 비교해 보십시오.")
    say()

    # --- 5. 복원 학습 -------------------------------------------------
    say(f"[5/6] RandomForest 복원 학습 (트리 {RF_TREES}개, random_state={RF_SEED} — s1:587)")
    featurize_one, fp_src = _load_featurizer()
    say(f"      지문: radius={FP_RADIUS} · bits={FP_BITS} · useChirality 미지정"
        f"(RDKit 기본값 False)")
    say(f"      지문 함수: {fp_src}")

    Xtr, keep_tr = featurize_frame(train_df, featurize_one)
    ytr = train_df["label"].to_numpy()[keep_tr]
    n_fail_tr = len(train_df) - len(keep_tr)
    if n_fail_tr:
        say(f"      ⚠️ 학습셋 지문 생성 실패 {n_fail_tr:,}건 — 학습에서 제외했습니다.")
        say("         s1 도 같은 처리를 했으나(s1:575-582), 실패 건수가 다르면")
        say("         학습 행 집합이 달라져 아래 대조가 실패합니다.")

    model = RandomForestClassifier(n_estimators=RF_TREES, random_state=RF_SEED)
    model.fit(Xtr, ytr)
    say(f"      학습 완료 — {len(ytr):,}건 사용 "
        f"(양성 {int((ytr == 1).sum()):,} / 음성 {int((ytr == 0).sum()):,})")

    meta = {
        "script": "s27_restore_split_from_manifest.py",
        "purpose": "공개 매니페스트로 되살린 Layer C 모델 (공개 피클 대조용)",
        "endpoint": "Ames bacterial reverse mutation",
        "restored_from": str(MANIFEST_CSV.name),
        "row_order": args.row_order,
        "source": src_desc,
        "fp_radius": FP_RADIUS,
        "fp_bits": FP_BITS,
        "n_estimators": RF_TREES,
        "random_state": RF_SEED,
        "n_train": int(len(ytr)),
        "n_train_positive": int((ytr == 1).sum()),
        "n_train_negative": int((ytr == 0).sum()),
        "n_validation": int(len(valid_df)),
        "dedup_key": "InChIKey[:14] (connectivity block)",
        "standardization": "LargestFragmentChooser + Uncharger + TautomerEnumerator.Canonicalize",
        "sklearn_version": sklearn.__version__,
        "sha256_ames_train_csv": sha_train,
        "sha256_ames_validation_csv": sha_valid,
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if RESTORED_PKL.resolve() == PUBLIC_PKL.resolve():
        say("[오류] 복원 모델 경로가 공개 피클과 같습니다. 덮어쓰지 않고 멈춥니다.")
        return EXIT_INPUT
    with open(RESTORED_PKL, "wb") as fh:
        pickle.dump({"model": model, "meta": meta}, fh)
    say(f"      저장: {_rel(RESTORED_PKL)} "
        f"({RESTORED_PKL.stat().st_size / 1024 / 1024:.1f} MB)")
    say(f"      공개 피클 {_rel(PUBLIC_PKL)} 은 건드리지 않았습니다.")
    say()

    # --- 6. 대조 (핵심) ----------------------------------------------
    say("[6/6] 공개 피클과 전건 대조  ← 이 스크립트의 핵심")
    if args.no_verify:
        say("      --no-verify 가 켜져 있어 대조를 건너뜁니다.")
        say(f"      → 종료코드 {EXIT_SKIPPED} (대조 통과인 0 과 구분합니다).")
        return EXIT_SKIPPED
    if not PUBLIC_PKL.exists():
        say(f"      공개 모델 피클이 없습니다: {_rel(PUBLIC_PKL)}")
        say("      → 대조를 **건너뜁니다**. 복원 자체는 위 단계에서 끝났습니다.")
        say("         (심사자는 피클을 갖고 있지 않을 수 있습니다. data/README.md:70 이")
        say("          밝힌 대로 모델 피클은 저장소에 없습니다. 복원 모델은")
        say(f"          {_rel(RESTORED_PKL)} 에 있습니다.)")
        say(f"      → 종료코드 {EXIT_SKIPPED} (대조 통과인 0 과 구분합니다).")
        return EXIT_SKIPPED

    try:
        pub_model, pub_meta = load_public_model(PUBLIC_PKL)
    except Exception as exc:  # noqa: BLE001
        say(f"[오류] 공개 피클을 읽지 못했습니다: {exc}")
        say("       scikit-learn 버전이 다르면 열리지 않을 수 있습니다"
            " (배포/requirements-dist.txt → 1.9.0).")
        return EXIT_INPUT

    say(f"      공개 피클 메타 — n_train={pub_meta.get('n_train')} · "
        f"split_mode={pub_meta.get('split_mode')} · "
        f"n_validation={pub_meta.get('n_validation')} · "
        f"n_estimators={pub_meta.get('n_estimators')}")
    for key, mine in (("n_train", meta["n_train"]),
                      ("n_validation", meta["n_validation"]),
                      ("n_estimators", RF_TREES),
                      ("random_state", RF_SEED),
                      ("fp_radius", FP_RADIUS),
                      ("fp_bits", FP_BITS)):
        theirs = pub_meta.get(key)
        if theirs is not None and theirs != mine:
            say(f"      ⚠️ 메타 불일치 — {key}: 공개 {theirs} / 복원 {mine}")

    Xte, keep_te = featurize_frame(valid_df, featurize_one)
    n_fail_te = len(valid_df) - len(keep_te)
    if n_fail_te:
        say(f"      검증셋 지문 생성 실패 {n_fail_te:,}건 — 대조에서 제외합니다.")
    sub = valid_df.iloc[keep_te].reset_index(drop=True)
    say(f"      대조 대상 {len(sub):,}건 (검증셋 {len(valid_df):,}건 − 지문 실패 {n_fail_te:,}건)")

    prob_new = positive_probability(model, Xte)
    prob_pub = positive_probability(pub_model, Xte)
    pred_new = (prob_new >= 0.5).astype(int)
    pred_pub = (prob_pub >= 0.5).astype(int)

    label_diff = np.flatnonzero(pred_new != pred_pub)
    prob_diff_abs = np.abs(prob_new - prob_pub)
    max_diff = float(prob_diff_abs.max()) if prob_diff_abs.size else 0.0
    n_prob_exact = int((prob_diff_abs == 0.0).sum())
    n_prob_over = int((prob_diff_abs > PROB_TOL).sum())

    say()
    say(f"      예측 라벨 일치   {len(sub) - len(label_diff):,} / {len(sub):,}건 "
        f"(불일치 {len(label_diff):,}건)")
    say(f"      양성 확률 완전일치 {n_prob_exact:,} / {len(sub):,}건 "
        f"· 최대 절대차 {max_diff:.3e} (허용 {PROB_TOL:.0e})")
    ok_tree, tree_msg = compare_forests(model, pub_model)
    say(f"      숲 구조 대조     {'일치' if ok_tree else '불일치/판정불가'} — {tree_msg}")
    say("                         (보조 증거입니다. scikit-learn 버전이 다르면 내부")
    say("                          구조가 달라질 수 있어 실패 판정에 쓰지 않습니다)")
    say()

    # 전건 일치 판정 — 진단 메시지를 내기 위해 assert 가 아니라 조건문으로 한다.
    # (통과 경로에서는 아래에서 assert 로 한 번 더 확인한다)
    if len(label_diff) or n_prob_over:
        say(BAR)
        say("  대조 실패 — 복원 모델과 공개 피클의 예측이 다릅니다")
        say(BAR)
        say(f"      라벨 불일치 {len(label_diff):,}건 · "
            f"확률 차 {PROB_TOL:.0e} 초과 {n_prob_over:,}건 "
            f"(최대 차 {max_diff:.3e})")
        show = sorted(set(label_diff.tolist())
                      | set(np.flatnonzero(prob_diff_abs > PROB_TOL).tolist()))
        say("      불일치 화합물 (최대 25건):")
        for i in show[:25]:
            r = sub.iloc[i]
            say(f"         · {r['skeleton_key']}  y={int(r['label'])}  "
                f"공개 P={prob_pub[i]:.6f}({pred_pub[i]}) / "
                f"복원 P={prob_new[i]:.6f}({pred_new[i]})  "
                f"{str(r['smiles'])[:44]}")
        if len(show) > 25:
            say(f"         ... 외 {len(show) - 25:,}건")
        say()
        say("      뜻 — 공개된 것(매니페스트 + TDC 원자료 + 이 저장소의 코드)만으로는")
        say("           논문의 Layer C 모델을 되살릴 수 없습니다. 모델 피클 자체를")
        say("           올리는 것이 유일한 재현 경로라는 근거가 됩니다.")
        say("      의심할 순서")
        say("        ① 학습 행 순서 — `--row-order manifest` 로 한 번 더 돌려 가립니다")
        say("           (4단계의 기준 SHA-256 을 채워 두면 학습 전에 가려집니다)")
        say("        ② scikit-learn 버전 — 배포/requirements-dist.txt 는 ==1.9.0 입니다")
        say(f"                            (지금 이 환경은 {sklearn.__version__})")
        say("        ③ RDKit 버전 — ==2026.3.6. 호변이성체 정규화가 달라지면")
        say("                        InChIKey14 부터 어긋나 3단계에서 먼저 걸립니다")
        say()
        say("      이 대조는 **Layer C 한 계층**에 대한 것입니다. Layer A 실측 DB·")
        say("      적용범위 캐시는 별개이므로, 논문 전체의 재현과는 범위가 다릅니다.")
        return EXIT_MISMATCH

    # 통과 경로의 불변식 확인 (여기까지 왔다면 반드시 참이다)
    assert not len(label_diff) and not n_prob_over, "전건 일치 판정이 어긋났습니다"

    say(BAR)
    say("  대조 통과 — 전건 일치")
    say(BAR)
    say(f"      {len(sub):,}건 전부 예측 라벨이 같고, 양성 확률의 최대 절대차는 "
        f"{max_diff:.3e} 입니다.")
    say("      뜻 — 공개된 것만으로 논문의 분할과 **Layer C 모델**이 되살아납니다.")
    say("           제3자 재현 경로가 증명되었습니다.")
    say("      범위 — 증명되는 것은 Layer C 한 계층입니다. Layer A 실측 DB")
    say("           (cache/m7_empirical.db)와 적용범위 캐시(cache/ad_train_fps.pkl)는")
    say("           별개이므로, 논문 전체가 재현된다는 뜻은 아닙니다.")
    say()
    say("      다음 단계 — 복원된 분할로 나머지 스크립트를 돌릴 수 있습니다")
    say("        s2 · s4 · s5 (data/ 에서 읽음) · s11 · s12 (논문자료/ 에서 읽음)")
    say("        (단, 논문 수치를 쓰는 단계는 공개 피클을 쓰십시오. 복원 모델은 대조용입니다)")
    return EXIT_OK


def _write_report() -> None:
    """화면 출력과 같은 내용을 파일로 남긴다."""
    try:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        OUT_REPORT.write_text("\n".join(_log_lines) + "\n", encoding="utf-8")
        print(f"\n기록 저장: {_rel(OUT_REPORT)}")
    except Exception as exc:  # noqa: BLE001
        print(f"\n(기록을 저장하지 못했습니다: {exc})")


def main() -> int:
    """어떤 경로로 끝나든 리포트를 남긴다.

    조인 실패·건수 불일치 같은 진단이 리포트에 남아야 하므로 try/finally 로 감싼다
    (예외로 끝나는 경우에도 남는다).
    """
    try:
        return run()
    finally:
        _write_report()


if __name__ == "__main__":
    raise SystemExit(main())
