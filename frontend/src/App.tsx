import { useState } from 'react';
import { analyse, extractText, type Result } from './api';

const List = ({ title, items }: { title: string; items: string[] }) =>
  items.length ? (<><h3>{title}</h3><ul>{items.map((item) => <li key={item}>{item}</li>)}</ul></>) : null;

export function App() {
  const [resume, setResume] = useState('');
  const [job, setJob] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [result, setResult] = useState<Result>();
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');

  async function task(label: string, work: () => Promise<void>) {
    setBusy(label); setError('');
    try { await work(); } catch (e) { setError(e instanceof Error ? e.message : String(e)); } finally { setBusy(''); }
  }

  const { keywords, ai } = result ?? {};

  return (
    <main>
      <h1>Resume and Job Match</h1>
      <p className="muted">See how your resume fits a job, what is missing and what you may be asked. Files are not saved.</p>

      <label>Upload resume (PDF, DOCX or TXT)
        <input type="file" accept=".pdf,.docx,.txt" disabled={!!busy}
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) void task('Reading file…', async () => { setResume((await extractText(file)).text); setResult(undefined); });
          }} />
      </label>
      <label>Resume text
        <textarea rows={8} value={resume} onChange={(e) => setResume(e.target.value)} />
      </label>
      <label>Job description
        <textarea rows={8} value={job} onChange={(e) => setJob(e.target.value)} />
      </label>
      <details>
        <summary>AI analysis (optional)</summary>
        <label>Anthropic API key
          <input type="password" autoComplete="off" value={apiKey} onChange={(e) => setApiKey(e.target.value.trim())} />
        </label>
        <p className="muted">With a key, both texts are sent to Anthropic and usage is billed to the key. The key is not saved.</p>
      </details>
      <button disabled={!!busy || !resume.trim() || !job.trim()}
        onClick={() => task('Analysing…', async () => { setResult(await analyse(resume, job, apiKey)); })}>Check match</button>
      <span role="status"> {busy}</span>
      {error && <p className="bad" role="alert">{error}</p>}

      {keywords && (
        <section aria-label="Keyword match">
          <h2>Keyword match: {keywords.score === null ? 'no known skills found in the job' : `${keywords.score}%`}</h2>
          <List title="Found in your resume" items={keywords.matched} />
          <List title="Missing: required" items={keywords.missing_required} />
          <List title="Missing: nice to have" items={keywords.missing_optional} />
          {!ai && <List title="Practice questions" items={keywords.questions} />}
          <p className="muted">This checks words, not meaning. It is not how any employer's system scores you.</p>
        </section>
      )}
      {result?.ai_error && <p className="bad" role="alert">{result.ai_error}</p>}
      {ai && (
        <section aria-label="AI analysis">
          <h2>AI fit score: {ai.score}/100</h2>
          <p>{ai.summary}</p>
          <List title="Strengths" items={ai.strengths} />
          <List title="Gaps" items={ai.gaps} />
          {ai.rewrites.length > 0 && <h3>Suggested rewrites (check each against the truth)</h3>}
          {ai.rewrites.map((r) => <blockquote key={r.before}><s>{r.before}</s><br />{r.after}<br /><small>{r.reason}</small></blockquote>)}
          {ai.questions.length > 0 && <h3>Likely interview questions</h3>}
          {ai.questions.map((q) => <details key={q.question}><summary>{q.question}</summary><p>{q.what_a_good_answer_covers}</p></details>)}
          <List title="Study plan" items={ai.study_plan} />
        </section>
      )}
    </main>
  );
}
