# -*- coding: utf-8 -*-
"""Build the included-study set and the PRISMA flow."""
import json
import os

import pandas as pd

# --- path bootstrap added by the repository build -------------------------
# Resolves the project root from the SCOPING_ROOT environment variable, or from
# this file's location when the script sits three levels below the project root.
import os as _os
_ROOTP = (_os.environ.get('SCOPING_ROOT')
          or _os.path.dirname(_os.path.dirname(_os.path.dirname(
              _os.path.abspath(__file__)))))
# -------------------------------------------------------------------------
ROOT = _ROOTP
ANA = os.path.join(ROOT, '03_数据', '08_分析用')
FP = os.path.join(ANA, 'PRISMA_链路_v2.json')

d = pd.read_csv(os.path.join(ANA, '分析数据集_final_v6.csv'), low_memory=False)
N = len(d)


rz = pd.read_csv(os.path.join(ANA, 'PRISMA_排除原因分类.csv'), encoding='utf-8', low_memory=False)
rz.columns = ['_nt', 'Key', 'Title', 'code', 'reason']
n_excluded_ta = len(rz)
rz['rkey'] = rz['reason'].astype(str).str.extract(r'^(R\d)', expand=False)
REASONS = {
    'no_nondental_3d_software_identified': 'R4',
    'outside_the_scope_of_dentistry': 'R3',
    'not_an_original_research_report': 'R2',
    'other_or_not_classifiable': 'R7',
    'outside_the_prespecified_date_window': 'R1',
}
n_ta_reasons = {k: int((rz['rkey'] == v).sum()) for k, v in REASONS.items()}
assert sum(n_ta_reasons.values()) == n_excluded_ta, (n_ta_reasons, n_excluded_ta)

n_ft = 1168
n_noft = n_excluded_ta - n_ft
n_new = 304
n_prog = 613
n_assess = n_prog + n_ft

ch = json.load(open(FP, encoding='utf-8'))
ch['identified'] = {'PubMed': 1727, 'Web of Science': 1695, 'IEEE Xplore': 304}
ch['identified_total'] = 3726
ch['duplicates_removed'] = 1170
ch['screened_title_abstract'] = 2556
ch['excluded_at_title_abstract'] = n_excluded_ta
ch['title_abstract_exclusion_reasons'] = n_ta_reasons
ch['fulltext_recheck'] = {
    'excluded_records_with_full_text_available': n_ft,
    'excluded_records_without_full_text': n_noft,
    'records_reclassified_as_eligible': n_new,
}
ch['assessed_for_eligibility_full_text'] = n_assess
ch['included'] = N
ch['excluded_after_fulltext_assessment'] = n_assess - N
ch['exclusion_breakdown'] = {
    're_assessed_records_not_eligible': n_ft - n_new,
    'excluded_at_full_text_screening': 47,
    'removed_from_previous_set_no_named_software': 4,
    'outside_prespecified_date_window': 3,
    'current_audit_narrative_review_or_unsupported_software': 2,
    'software_scope_not_a_nondental_3d_package': 8,
}
ch['previous_set_removals'] = 17
ch['final_included'] = N
json.dump(ch, open(FP, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

print('筛查阶段排除:', n_excluded_ta, n_ta_reasons)
print('全文评估 %d，排除 %d，纳入 %d' % (n_assess, n_assess - N, N))
cb = ch['exclusion_breakdown']
print('排除拆分合计 %d + %d + %d + %d + %d + %d = %d ?= %d' % (
    cb['re_assessed_records_not_eligible'], cb['excluded_at_full_text_screening'],
    cb['removed_from_previous_set_no_named_software'], cb['outside_prespecified_date_window'],
    cb['current_audit_narrative_review_or_unsupported_software'],
    cb['software_scope_not_a_nondental_3d_package'], sum(cb.values()),
    ch['excluded_after_fulltext_assessment']))
print('身份式：%d - %d = %d ?= %d' % (
    ch['assessed_for_eligibility_full_text'], ch['excluded_after_fulltext_assessment'],
    ch['assessed_for_eligibility_full_text'] - ch['excluded_after_fulltext_assessment'], ch['included']))
print('身份式：%d - %d = %d ?= %d' % (
    ch['identified_total'], ch['duplicates_removed'],
    ch['identified_total'] - ch['duplicates_removed'], ch['screened_title_abstract']))
print('身份式：%d - %d = %d ?= %d' % (
    ch['screened_title_abstract'], ch['excluded_at_title_abstract'],
    ch['screened_title_abstract'] - ch['excluded_at_title_abstract'], n_prog))
