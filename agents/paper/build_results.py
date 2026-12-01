"""Build paper tables/figures only from the independently validated study JSON."""
import hashlib
import json
from pathlib import Path
import re
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/sqlp-matplotlib")
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

PAPER=Path(__file__).resolve().parent
source=PAPER/'inputs/original-study.json'
summary=json.loads(source.read_text())
primary = [c for c in summary['cohorts'] if c['schema_variant'] != 'join_views_required']
assert len(primary)==24 and all(c['repetitions']==3 and not c.get('validation_errors') for c in primary)
primary_calls=sum(m['generation_calls'] for c in primary for m in c['languages'].values())
primary_outputs=sum(m['attempts'] for c in primary for m in c['languages'].values())
assert (primary_calls,primary_outputs)==(1980,2340)
required_views=[c for c in summary['cohorts'] if c['schema_variant']=='join_views_required']
assert len(required_views)==3 and all(c['repetitions']==3 and not c.get('validation_errors') for c in required_views)
required_calls=sum(m['generation_calls'] for c in required_views for m in c['languages'].values())
required_outputs=sum(m['attempts'] for c in required_views for m in c['languages'].values())
assert (required_calls,required_outputs)==(216,216)
assert all(m['attempts']==m['correct']==m['root_view_uses']==36
           for c in required_views for m in c['languages'].values())
models=[('sol','Sol','#2468c9'),('luna','Luna','#9b4bad'),('astra','Astra','#d17626')]

def cohort(name,protocol='native',variant='base',batch=1,dataset='chinook'):
    return next(c for c in summary['cohorts'] if c['id']==f'{dataset}-{name}-{protocol}-b{batch}-{variant}')

def delta(languages):
    return 100*(languages['sqlp']['total_tokens']/languages['sql']['total_tokens']-1)

plt.rcParams.update({'font.size':8,'font.family':'DejaVu Serif','axes.spines.top':False,
  'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(6.85,2.12),layout='constrained')
for short,label,color in models:
    axes[0].plot([1,4,12],[delta(cohort(short,'json_batch',batch=b)['languages']) for b in (1,4,12)],
      marker='o',markersize=3.4,color=color,label=label,linewidth=1.4)
    for variant,style in [('narrow','-'),('wide16','--')]:
        c=cohort(short,variant=variant,dataset='path')
        axes[1].plot([1,2,4,6],[delta(c['per_depth'][str(d)]) for d in (1,2,4,6)],
          marker='o' if variant=='narrow' else 's',markersize=2.8,color=color,
          linestyle=style,linewidth=1.2,alpha=1 if variant=='narrow' else .65)
for ax in axes:
    ax.axhline(0,color='#444444',linewidth=.8,linestyle=':')
    ax.grid(axis='y',alpha=.15)
    ax.set_ylabel('Total-token change (%)')
axes[0].set_xticks([1,4,12]);axes[0].set_xlabel('(a) Questions per JSON batch, Chinook')
axes[0].legend(frameon=False,ncol=3,loc='lower left',fontsize=7,columnspacing=.8)
axes[1].set_xticks([1,2,4,6]);axes[1].set_xlabel('(b) Maximum role-path depth, constructed tasks')
axes[1].text(.03,.03,'Solid: 2 tables   Dashed: 18 tables',transform=axes[1].transAxes,fontsize=6.8)
figures=PAPER/'figures';figures.mkdir(exist_ok=True)
fig.savefig(figures/'crossover.pdf',metadata={'CreationDate':None,'ModDate':None})
plt.close(fig)

# Superseded NatSQL prompts stay in the original archive, not this comparison.
paired_primary=[c for c in primary if c['protocol']!='natsql_native']
paired_calls=sum(m['generation_calls'] for c in paired_primary for m in c['languages'].values())
paired_outputs=sum(m['attempts'] for c in paired_primary for m in c['languages'].values())
assert (len(paired_primary),paired_calls,paired_outputs)==(21,1872,2232)
corrected_path=PAPER/'inputs/corrected-natsql.json'
corrected=json.loads(corrected_path.read_text())
assert corrected['complete'] and corrected['actual_validated_calls']==324 and corrected['validated_reports']==18
assert all(m['attempts']==36 for langs in corrected['models'].values() for m in langs.values())
assert all(m['convert_failures']==0 for langs in corrected['models'].values() for m in langs.values())
sensitivity_path=PAPER/'inputs/guide-sensitivity.json'
sensitivity=json.loads(sensitivity_path.read_text())
assert sensitivity['complete'] and sensitivity['actual_validated_calls']==108
assert sensitivity['validated_reports']==9
assert sensitivity['control_summary_sha256']==hashlib.sha256(corrected_path.read_bytes()).hexdigest()
assert all(m['attempts']==36 and m['convert_failures']==0 for m in sensitivity['natsql_models'].values())
assert [sensitivity['natsql_models'][model]['correct'] for model in ('gpt-6.1-sol','gpt-6-luna','gpt-6-astra')]==[36,35,36]
assert all(sensitivity['natsql_models'][model]['input_tokens']-corrected['models'][model]['natsql']['input_tokens']==2592 for model in sensitivity['natsql_models'])
official_path=PAPER/'inputs/official-natsql.json'
official=json.loads(official_path.read_text())
assert official['official_gold_rows']==1034 and official['database_count']==20
assert official['reconstruction_configurations']==6 and official['total_reconstructions']==6204
assert official['new_model_calls']==0
rows=[];claims=[]
for short,label,_ in models:
    model={'sol':'gpt-6.1-sol','luna':'gpt-6-luna','astra':'gpt-6-astra'}[short]
    metrics=corrected['models'][model]
    answers=' & '.join(f"{metrics[lang]['correct']}/36" for lang in ('sql','sqlp','natsql'))
    totals=' & '.join(f"{metrics[lang]['total_tokens']:,}".replace(',',r'\,') for lang in ('sql','sqlp','natsql'))
    rows.append(f'{label} & {answers} & {totals} '+chr(92)*2)
    claims.append({'model':label,'corrected_native':metrics,
      'corrected_sqlp_minus_sql_pct':delta(metrics),
      'corrected_sqlp_minus_natsql_pct':100*(metrics['sqlp']['total_tokens']/metrics['natsql']['total_tokens']-1),
      'original_native_delta_pct':delta(cohort(short)['languages']),
      'original_batch12_delta_pct':delta(cohort(short,'json_batch',batch=12)['languages']),
      'depth6_narrow_delta_pct':delta(cohort(short,variant='narrow',dataset='path')['per_depth']['6']),
      'depth6_wide_delta_pct':delta(cohort(short,variant='wide16',dataset='path')['per_depth']['6'])})
text=r'''\begin{table}[t]
\caption{Corrected-guide native comparison: twelve questions repeated three
times, one attempt per language; all failures included. Totals are provider
input plus output, including guides and reasoning. These guides are a separate
revision from the JSON/path study in Fig.~\ref{fig:crossover}.}
\label{tab:results}
\centering\footnotesize
\begin{tabular}{@{}lrrr rrr@{}}
\toprule
 & \multicolumn{3}{c}{Snapshot-answer matches} & \multicolumn{3}{c}{Total tokens}\\
Model & SQL & SQLP & NatSQL & SQL & SQLP & NatSQL\\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
\end{table}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth]{figures/crossover.pdf}
\caption{Original fixed-guide SQL/SQLP comparisons, high reasoning and an
8,192-output-token cap per request. Points sum matched tasks across three
repetitions. (a) All JSON cells match 36/36 answers per language/model; size one
controls output format. (b) Each depth uses eight matched families; dashed
lines add sixteen irrelevant tables. Change is
$100(\sum T_P-\sum T_S)/\sum T_S$, using full input-plus-output totals;
negative values favor SQLP. Lines connect tested settings, not evaluated
intermediate depths; this is not a significance or depth-only causal estimate.}
\label{fig:crossover}
\end{figure*}

\paragraph{A context-dependent token payoff}
The original SQL/SQLP matrix has 1,872 generation calls and 2,232 outputs across
twelve Chinook questions and 32 constructed templates, three models and three
repetitions. Returned IDs are \texttt{gpt-6.1-sol}, \texttt{gpt-6-luna}, and
\texttt{gpt-6-astra}; collection was on November 6, 2026. These guides add 43
SQLP input tokens per call. At JSON size one, SQLP totals are higher; sizes
four/twelve are lower for all models (Fig.~\ref{fig:crossover}a).
Size-twelve reductions are 3.12--10.71\%, with all answers matching. Both
languages benefit from batching; these are additional within-batch differences
under the same guides/format.

\paragraph{Tested path and catalog variants}
All six model/catalog cells use more SQLP tokens at depths one/two and fewer
at four/six. Depth-six reductions are 5.17--5.90\% with two tables and
2.05--3.08\% with eighteen. Sol and Astra match all 96 answers per
language/catalog. Narrow-catalog Luna matches 92/96 SQL and 95/96 SQLP;
both match 96/96 in the wider catalog. Two SQL errors use undefined aliases,
two choose the wrong terminal alias, and SQLP's failure capitalizes an exact-case
role. The 1,147/1,152 primary matches also match both alternate graphs;
these small constructed results establish neither an accuracy ranking nor
general equivalence.

\paragraph{Correcting and checking the NatSQL baseline}
An earlier 108-call NatSQL calibration omitted native flat IN from its guide;
its failed long-chain encodings cannot establish SQLP superiority. Those
records are preserved. We added corresponding unrelated existence examples to
all three guides and ran a separate 324-call comparison (Table~\ref{tab:results}).
All 108 NatSQL outputs convert; three Luna failures are five-second execution
timeouts after generating excessive IN blocks/cross joins. Original V1.6 code
gives the same outcomes on the saved text. SQL's lone error chooses a wrong
media-type literal. SQLP uses 0.32--0.53\% more total tokens than SQL and
8.34--14.60\% fewer than NatSQL, including chosen guide premiums: 30 SQLP and
168 NatSQL input tokens per call relative to SQL. This is not an intrinsic
representation advantage.

A separate post-hoc sensitivity clarifies that IN creates a membership block,
adding 72 input tokens per call. Across all 108 new NatSQL attempts, matches
become 36/35/36 for Sol/Luna/Astra, from 36/33/36; totals rise to
73,134/81,105/73,052. The SQL/SQLP controls are reused, not new observations.
This is guide sensitivity, not a selected replacement or general accuracy ranking.

Separately, unchanged code reconstructs all 1,034 official Spider development
gold examples using published RESDSQL schema metadata. The README's code/gold
combination matches 970/1,034 executions for NatSQL and 1,003/1,034 for
NatSQL\_G. These approach, but do not exactly reproduce, its published
percentages. This validates gold reconstruction, not the original trained
text-to-SQL system or our project-authored task meanings.

\paragraph{Prejoined views}
The depth-three control adds nine views and 106 columns, retaining base tables.
Expanded-schema cells all match 36/36. Input rises from 20,001/20,517 to
64,269/64,785 tokens per repetition for SQL/SQLP. Root-view adoption is only
25/108 SQL and 2/108 SQLP attempts. A separate post-hoc 216-call follow-up
requires view roots equally: each language uses views and matches answers in
108/108 attempts. These are full-catalog exposure/use controls, not optimized
workload-driven view selection.
'''
(PAPER/'results.tex').write_text(text)
primary_bytes=json.dumps({'selection':'original SQL/SQLP matrix, excluding superseded NatSQL guide calibration','cohorts':paired_primary},sort_keys=True,indent=2).encode()
required_bytes=json.dumps({'selection':'schema_variant == join_views_required','cohorts':required_views},sort_keys=True,indent=2).encode()
corrected_bytes=json.dumps(corrected,sort_keys=True,indent=2).encode()
sensitivity_bytes=json.dumps(sensitivity,sort_keys=True,indent=2).encode()
official_bytes=json.dumps(official,sort_keys=True,indent=2).encode()
(PAPER/'claims-machine.json').write_text(json.dumps({
 'primary_evidence_sha256':hashlib.sha256(primary_bytes).hexdigest(),
 'api_experiment_calls':paired_calls,'query_outputs':paired_outputs,'models':claims,
 'superseded_natsql_guide':{'generation_calls':108,'status':'archived calibration; excluded from comparative claims'},
 'required_view_followup':{'evidence_sha256':hashlib.sha256(required_bytes).hexdigest(),
 'generation_calls':required_calls,'query_outputs':required_outputs,
 'each_language':{'attempts':108,'snapshot_matches':108,'view_root_uses':108},
 'scope':'post-hoc required-use follow-up after low optional-view adoption'},
 'corrected_native':{'source_summary_sha256':hashlib.sha256(corrected_path.read_bytes()).hexdigest(),
 'evidence_sha256':hashlib.sha256(corrected_bytes).hexdigest(),'generation_calls':324,'query_outputs':324,
 'scope':'separate matched-guide correction; same two unrelated examples, unchanged task facts'},
 'natsql_guide_sensitivity':{'source_summary_sha256':hashlib.sha256(sensitivity_path.read_bytes()).hexdigest(),
 'evidence_sha256':hashlib.sha256(sensitivity_bytes).hexdigest(),'generation_calls':108,'query_outputs':108,
 'scope':'post-hoc guide sensitivity, unchanged corresponding SQL/SQLP controls','models':sensitivity['natsql_models']},
 'official_natsql_validation':{'source_summary_sha256':hashlib.sha256(official_path.read_bytes()).hexdigest(),
 'evidence_sha256':hashlib.sha256(official_bytes).hexdigest(),'official_gold_examples':1034,
 'reconstructions':6204,'new_model_calls':0,'scope':'gold-query reconstruction; not trained-model replication'},
 'historic_archive':{'experimental_calls':2628,'generated_outputs':2988,
 'note':'includes108superseded NatSQL calibration calls; provider manuscript review is separate'},
 'scope':'exploratory; correlated repetitions; pending human interpretation review'},indent=2))
print(json.dumps([{'model':c['model'],'sqlp_vs_sql':c['corrected_sqlp_minus_sql_pct'],'sqlp_vs_natsql':c['corrected_sqlp_minus_natsql_pct']} for c in claims],indent=2))
