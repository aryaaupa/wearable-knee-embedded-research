"""Audit current artifacts; software checks cannot certify scientific novelty."""
from pathlib import Path
import json,csv,hashlib,datetime
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'submission/nature_biotechnology'
def main():
    recorded=json.loads((ROOT/'reports/READINESS.json').read_text())
    host=json.loads((ROOT/'results/host_validation.json').read_text())
    targets=json.loads((ROOT/'results/target_compilation.json').read_text())['targets']
    mismatches=[p for p,h in recorded['source_sha256'].items() if not (ROOT/p).exists() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    current_sources_match=not mismatches
    possible=[ROOT/'manuscript/main.tex',ROOT/'manuscript/main.docx',ROOT/'manuscript/main.pdf',ROOT/'research_checkpoint/manuscript/main.tex',ROOT/'research_checkpoint/manuscript/main.pdf']
    found=[str(p.relative_to(ROOT)) for p in possible if p.exists()]
    guidance=json.loads((DEST/'official_source_audit.json').read_text())
    keys=['aims','content_types','preparing','initial_submission','presubmission','editorial_process','editorial_policies','ai_policy','formatting']
    verified=all(any(r['key']==k and r.get('status')==200 and r.get('main_text_characters',0)>100 for r in guidance) for k in keys)
    claims=[
      ('C01','Integer mean and interval arithmetic match the specified reference','supported as software correctness only','results/host_validation.json',f'{host["unit_tests"]} unit tests; {host["sequences"]} randomized host sequences; inputs already estimated tilt'),
      ('C02','Known supplied Gaussian uncertainty arithmetic is conservative','conditional mathematical implementation','firmware/src/wearable.c; docs/NUMERICAL_ASSUMPTIONS.md','Does not validate external noise/calibration assumptions or distribution-shift coverage'),
      ('C03','M0+ and M4 firmware-core section sizes are available','supported as compiler-derived only','results/target_compilation.json','Four freestanding synthetic harness builds; no board execution'),
      ('C04','40 bytes BSS means complete peak wearable RAM is 40 bytes','unsupported','results/target_compilation.json','BSS omits stack/call chains/runtime helpers/acquisition/fusion/radio/RTOS'),
      ('C05','The code runs correctly on a physical MSPM0G3507','not demonstrated','reports/TARGET_COMPILATION.md','No vendor BSP, board execution or peripheral acquisition evidence'),
      ('C06','The method reduces measured energy or latency','not demonstrated','docs/EVIDENCE_POLICY.md','No physical/emulated timing or validated system-energy model'),
      ('C07','Sparse raw IMUs accurately reconstruct anatomical knee motion','not demonstrated','README.md','Core input is supplied tilt, not raw IMU; no independent motion accuracy test'),
      ('C08','Knee abduction, axial rotation, shear or net moments are validated','not demonstrated','manuscript/PAPER_STATUS.md','No target-specific independent kinematic/kinetic reference study executed'),
      ('C09','ACL force, strain or injury risk is validated','unsupported','docs/EMBEDDED_PAPER_PROTOCOL.md','No ligament/tissue reference or injury outcomes'),
      ('C10','A new physics-informed/ML estimator outperforms strong baselines','not demonstrated','docs/EMBEDDED_PAPER_PROTOCOL.md','No such comparative experiment is present'),
      ('C11','The project establishes a novel biotechnology capability','not established in current assessment','submission/nature_biotechnology/READINESS_ASSESSMENT.md','Requires substantive scientific result and appropriate independent evidence'),
      ('C12','A completed manuscript and verified complete bibliography are present','missing','ARCHIVE_RECOVERY.md','Original archive not recovered; pasted text is the protocol'),
      ('C13','The current guidance permits a presubmission enquiry','false for this journal','https://www.nature.com/nbt/submission-guidelines/presubmission-enquiries','Official guidance says no presubmission enquiries'),
      ('C14','A journal submission or human declaration has been made','false','submission/nature_biotechnology/HUMAN_DECLARATIONS.md','No submission or editor contact; human statements uncompleted'),
    ]
    with (DEST/'CLAIM_EVIDENCE.csv').open('w',newline='') as f:
      w=csv.writer(f);w.writerow(['id','claim','status','evidence','limitation']);w.writerows(claims)
    blocks=['No completed manuscript/source and complete study evidence currently available','No demonstrated original biotechnology-relevant capability','No independent biomechanical reference validation','Novelty/strong baseline comparisons not established','Human scientific interpretation, authorship and declarations unresolved']
    report=dict(audit_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),assessment_kind='artifact verification plus explicitly stated scientific assessment; not an editorial decision',target_journal='Nature Biotechnology',ready_for_submission=False,blocking_reasons=blocks,official_guidance_verified=verified,current_recorded_sources_match=current_sources_match,source_mismatches=mismatches,actual_manuscript_artifacts=found,recorded_host_tests=host['unit_tests'],recorded_host_sequences=host['sequences'],target_builds=len(targets),evidence_class='host correctness and target compiler outputs only',clinical_validation=False,board_measurement=False,original_archive_restored=(ROOT/'research_checkpoint').exists(),uploaded_text_classification='project protocol, not manuscript',agent_side_submission_permitted=False)
    (DEST/'readiness_audit.json').write_text(json.dumps(report,indent=2))
    table=['# Recorded compiler evidence','','Four target builds from actual stored outputs. Sizes are sections in a freestanding synthetic harness, not complete wearable memory or timing/energy measurements.','', '| CPU | Build | Text bytes | Data bytes | BSS bytes |','|---|---|---|---|---|']
    for r in targets:table.append(f'| {r["cpu"]} | {r["mode"]} | {r["text_bytes"]} | {r["data_bytes"]} | {r["bss_bytes"]} |')
    table+=['',f'Recorded sources match their verification manifest: {current_sources_match}. Host test count {host["unit_tests"]}; randomized arithmetic sequences {host["sequences"]}. These are software units, not participants or biological validation.']
    (DEST/'RECORDED_EVIDENCE.md').write_text('\n'.join(table)+'\n')
    assert verified,'Official guidance retrieval incomplete; inspect source audit.'
    assert current_sources_match,'Source/record mismatch; do not rely on old results.'
    assert len(targets)==4 and host['status']=='passed'
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
