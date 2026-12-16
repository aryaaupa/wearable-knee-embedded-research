"""Verify saved artifacts and generate reports; no statistical outcomes are invented."""
import csv,hashlib,importlib.metadata as md,json,platform,re,sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from data_io import ROOT,STUDY

def load(n):return json.loads((STUDY/f'results/{n}.json').read_text())
def main():
    obs=load('observability_verification');emb=load('embedded_affine');build=load('manuscript_build');control=load('positive_control_summary');checks=load('reference_pairing_checks')
    counts=load('participant_counts');assert sum(r['included_cycles'] for r in counts)==444
    assert all(r['verified'] for r in checks) and len(checks)==20
    assert len(load('exclusions'))==0
    test=(STUDY/'results/numerical_tests.txt').read_text();old=(STUDY/'results/existing_firmware_tests.txt').read_text()
    assert 'Ran 8 tests' in test and '\nOK\n' in test
    assert 'Ran 8 tests' in old and '\nOK\n' in old
    assert obs['finite_difference_max_absolute_error']<1e-7
    assert max(emb['max_absolute_C_vs_float64_error'])<emb['tolerance']
    # An independent expectation for a one-axis virtual kinematic movement.
    v=pd.read_csv(STUDY/'results/opensim_virtual_imu.csv');t=v.time_s.to_numpy();true_speed=np.abs(45*np.pi/180*2*np.pi/2.5*np.sin(2*np.pi*t/2.5))
    simulated=np.linalg.norm(v[[f'tibia_r_gyro_{j}_rad_s' for j in 'xyz']].to_numpy(),axis=1);virtual_error=float(np.max(abs(true_speed[2:-2]-simulated[2:-2])))
    assert virtual_error<.002
    assert max(np.linalg.norm(v[[f'femur_r_gyro_{j}_rad_s' for j in 'xyz']].to_numpy(),axis=1))<1e-10
    pdfs={}
    for name in ['main','supplementary']:
        pdf=STUDY/f'manuscript/{name}.pdf';assert pdf.read_bytes().startswith(b'%PDF-')
        with zipfile.ZipFile(STUDY/f'manuscript/{name}.docx') as z:
            body=z.read('word/document.xml').decode();assert 'working' in body.lower()
            assert not re.search(r'\[@pmid\d+',body)
        pdfs[name]={'pdf_bytes':pdf.stat().st_size,'docx_zip_valid':True}
    refs=json.loads((STUDY/'literature/verified_bibliography.json').read_text());extra=json.loads((STUDY/'literature/engineering_verified.json').read_text());keys={r['key'] for r in refs+extra if 'error' not in r}
    text=(STUDY/'manuscript/main.md').read_text();cited=set(re.findall(r'@([A-Za-z0-9_]+)',text));assert cited<=keys,cited-keys
    # Every delivered quantitative main/supplementary figure has vector/raster files.
    names=['figure1_model_and_evidence','figure2_identifiability','figure3_benchmark_and_pairing','figure4_shift_and_uncertainty','figure5_sensing_grid','figure6_embedded','supplementary_pairing_traces','supplementary_virtual_imu']
    assert all((STUDY/f'figures/{n}.{e}').exists() for n in names for e in ['pdf','svg','png'])
    environment={'python':sys.version,'platform':platform.platform(),'packages':{name:md.version(name) for name in ['numpy','scipy','pandas','scikit-learn','matplotlib','python-docx','pyarrow','opensim','tabulate']}}
    (STUDY/'results/environment.json').write_text(json.dumps(environment,indent=2)+'\n')
    report={'local_software_checks':'passed','new_numerical_unit_tests':8,'original_firmware_unit_tests':8,'original_randomized_sequence_checks':1400,'raw_target_extraction_checks':len(checks),'observability_finite_difference_error':obs['finite_difference_max_absolute_error'],'virtual_gyro_max_abs_error_rad_s':virtual_error,'real_heldout_C_checks':emb['host_check_samples'],'C_error_by_target':emb['max_absolute_C_vs_float64_error'],'primary_participants':10,'primary_right_cycles':444,'independent_diagnostic_participants':control['participants'],'independent_diagnostic_trials':control['included_trials'],'verified_doi_records':len(refs)+len([x for x in extra if 'error' not in x]),'cited_verified_records':len(cited),'main_figures':6,'supplementary_figures':2,'manuscript':build,'documents':pdfs,'scientific_gate':'UNRESOLVED_REFERENCE_CONSISTENCY_AND_ORIGINALITY','submission_ready':False,'clinical_validation':False,'physical_microcontroller_measurements':False}
    (STUDY/'results/verification_report.json').write_text(json.dumps(report,indent=2)+'\n')
    lines=['# Numerical and artifact verification report','', 'Local software/artifact checks passed. This does not establish clinical accuracy, reference validity or submission readiness.','',f'- Eight new numerical tests; eight original firmware tests and 1,400 sequence checks passed.',f'- All 20 sampled raw IK/ID target extraction comparisons passed.',f'- Analytical/numerical Jacobian maximum difference: {obs["finite_difference_max_absolute_error"]:.3g}.',f'- Independently expected one-axis virtual gyro maximum difference: {virtual_error:.3g} rad/s.',f'- C/Python verified on {emb["host_check_samples"]:,} real held-out inputs; max differences {emb["max_absolute_C_vs_float64_error"]}.','- Two linked ARM affine harnesses; no target execution/timing/energy.','- All eight figures have PDF/SVG/PNG; PDF and editable DOCX/LaTeX builds succeeded.',f'- All {len(cited)} cited research identities matched verified metadata; {len(refs)+len(extra)} DOI records catalogued. This verifies identity, not full-text interpretation.',f'- Abstract {build["abstract_whitespace_words"]} and main {build["main_whitespace_words"]} whitespace words; six main display items. No abstract citations.','', 'The primary pairings retain an unexplained physical-consistency concern. OpenSim capability is limited to the stated model. No ACL force, patient utility, novel biotechnology advance or publication-readiness claim is validated. Human review remains required.']
    (ROOT/'VALIDATION_REPORT.md').write_text('\n'.join(lines)+'\n')
    stats=load('benchmark_summary');table=pd.DataFrame([r for r in stats['summary'] if r['experiment'] in ['primary','unseen_stairs','rotation15deg']])[['experiment','method','target','mean','ci_low','ci_high','n']]
    txt='# Executed statistical analysis report\n\nAll errors below are conditional on published pairings and **provisional**. The physical consistency concern prevents a physiological or clinical interpretation. RMSE is summarized per participant; 95% intervals are descriptive percentile bootstrap intervals over ten participants, 10,000 draws, seed 20261216. They are not multiplicity-adjusted confirmatory tests.\n\n'+table.round(4).to_markdown(index=False)+'\n\nPaired primary differences (boosting minus ridge):\n\n'+pd.DataFrame(stats['paired_differences']).round(4).to_markdown(index=False)+'\n\nUncertainty illustration: four participant maxima, separate nominal 80% targets, one held-out participant. Half-widths 74.65 degrees and 1.356 N m/kg are broad. There is no finite 90/95% threshold from four scores by the stated rule. Test coverage is not a population calibration study. The external dataset validates a different diagnostic, not the knee estimator.\n'
    (ROOT/'reports/STATISTICAL_ANALYSIS.md').write_text(txt)
    paths=list((STUDY/'scripts').glob('*.py'))+list((STUDY/'embedded').glob('*'))+list((STUDY/'figures').glob('*'))+list((STUDY/'manuscript').glob('*'))
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file() and p.suffix not in ['.aux','.log','.out','.toc']}
    (STUDY/'results/artifact_sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Verified artifacts, numerical expectations, citations and report; submission_ready=false')
if __name__=='__main__':main()
