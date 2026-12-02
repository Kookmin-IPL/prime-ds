# 표 S1 확장안 — 경보 예외 열

기존 표 S1(경보별 출처·정밀도, 근거 `layer_b_trainset_calls.csv`)에 **Exception** 열을 추가합니다. 예외가 없는 경보는 "—" 로 둡니다.

| Alert | Source | Fires (train) | Precision | **Exception** |
|---|---|---:|---:|---|
| Aromatic amine | Ashby–Tennant | 820 | 69.8% | **para-sulfonyl aniline; anthranilate ester** (아래 주석) |
| N-hydroxy intermediate | metabolic fragment | 1,164 | 80.8% | — |
| Nitro group (aromatic) | Ashby–Tennant | 907 | 84.3% | — |
| Polycyclic aromatic hydrocarbon | Benigni–Bossa (algorithmic) | 616 | 87.3% | — |
| Heterocyclic PAH | Benigni–Bossa (algorithmic) | 460 | 85.4% | — |
| Alkylating agent (sp3 halide) | Ashby–Tennant | 346 | 67.6% | — |
| Epoxide / aziridine | Ashby–Tennant | 271 | 77.5% | — |
| Epoxide bioactivation | metabolic fragment | 237 | 74.7% | — |
| N-nitroso | Ashby–Tennant | 147 | 85.7% | — |
| Azo aromatic | Ashby–Tennant | 139 | 61.9% | — |
| Quinone (para) | Ashby–Tennant | 118 | 78.0% | — |
| Aldehyde | Ashby–Tennant | 117 | 53.8% | — |
| Aldehyde oxidase substrate | metabolic fragment | 117 | 53.8% | — |
| α,β-Unsaturated lactone | Benigni–Bossa SA10-derived | 95 | 58.9% | — |
| Hydrazine | Ashby–Tennant | 59 | 78.0% | — |
| Activated aryl halide | Ashby–Tennant | 58 | 60.3% | — |
| Azide | Benigni–Bossa SA22 | 52 | 96.2% | — |
| Aromatic nitroso | Ashby–Tennant | 47 | 89.4% | — |
| Nitro group (aliphatic) | Ashby–Tennant | 37 | 59.5% | — |
| Aflatoxin-like | Benigni–Bossa | 30 | 80.0% | — |
| Aromatic N-oxide | Ashby–Tennant | 24 | 70.8% | — |
| Aromatic N-oxide (CYP metabolite) | metabolic fragment | 24 | 70.8% | — |
| Acyl halide | Benigni–Bossa | 23 | 91.3% | — |
| Quinone (ortho) | Ashby–Tennant | 20 | 70.0% | — |
| Alkyl azoxy | Ashby–Tennant | 19 | 47.4% | — |
| Triazene | Benigni–Bossa SA22 | 16 | 87.5% | — |
| Methylol (N-methylol) | Ashby–Tennant | 4 | 50.0% | — |

**주석 (표 S1 하단에 넣을 것)**

> **a-1.** 2026-09-29 정정 — Azide 와 Triazene 의 표시 이름이 SMARTS 와 서로 바뀌어 있었다. `[N]=[N]=[N]`(누적 이중결합)은 아자이드, `[N]=[N]-[N]`은 트리아젠이다. 이름만 맞바꾸었고 발화 건수·정밀도·판정 결과는 변하지 않는다. 두 경보 모두 Benigni/Bossa SA22_gen 에서 온 것이다.


> **a.** 정밀도는 학습 분할(5,309 화합물, 양성 유병률 56.5%)에서 측정한 것으로, 경보 선택의 근거이며 성능 보고값이 아니다. 유병률 이하인 네 경보(Aldehyde, Aldehyde oxidase substrate, Alkyl azoxy, Methylol)는 그대로 표시하였다. 알킬 아조옥시는 정밀도가 가장 낮으나 ICH M7 §7.5 의 우려 코호트에 해당하므로 성능과 무관하게 유지한다.
>
> **b.** 대사 활성화 단편 중 두 쌍은 대응하는 경보와 동일한 SMARTS 를 쓴다 — Aromatic N-oxide(`[n+][O-]`)와 Aldehyde(`[CH1](=O)[#6]`). 따라서 같은 화합물을 지목하며 경보 판정을 바꾸지 않는다. 보고서에서 직접 경보와 생체활성화 유래 경보를 구분해 표시하기 위해 별도 이름으로 유지한다. 건수와 정밀도가 소수점까지 일치하는 것이 그 증거다.
>
> **c.** 방향족 아민 경보의 예외 두 건은 다음과 같다.
>
> | Exception | SMARTS | Withheld when | Exempted (train) |
> |---|---|---|---|
> | para-sulfonyl aniline | `[NX3;H2,H1;!$(N[C,S,P]=[O,S]);!$(N-[N,O])]-c1ccc([SX4](=O)(=O))cc1` | azo linkage present | 19 (all Ames-negative) |
> | anthranilate ester | `[NX3;H2,H1;!$(N[C,S,P]=[O,S]);!$(N-[N,O])]-c1ccccc1[CX3](=O)[OX2][#6]` | azo linkage present; two or more aromatic amines | 13 (all Ames-negative) |
>
> 두 예외는 학습 분할의 경보 발화 집단(820 화합물) 안에서 Ames 양성과 음성을 가르는 부분구조 환경을 탐색해 도출하였다. 접히지 않은 Morgan 환경(반경 2)을 사용해 각 특징이 정확히 하나의 원자 환경에 대응하도록 하였고, 지지 15 화합물 이상 · 효과 20 %p 이상 · Fisher 정확검정 Benjamini–Hochberg 보정 q < 0.05 · Murcko 골격 5-fold 중 4 이상에서 동일 방향을 요구하였다. 통과한 38 개 후보 중 한계 위양성:진양성 비가 4:1 이상인 것을 탐욕적으로 선택하고, 기전이 확인된 것만 SMARTS 로 고정하였다. 통계적으로 유의하였으나 기전으로 설명되지 않은 패턴(특정 β-아드레날린 약물군을 지목한 환경)은 데이터셋 구성의 산물로 판단하여 채택하지 않았다. 검증 분할은 최종 성능 보고에만 한 차례 사용하였다.
