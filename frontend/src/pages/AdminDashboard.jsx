import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js';
import { Doughnut, Bar } from 'react-chartjs-2';
import { adminApi } from '../api/client';
import './AdminDashboard.css';

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

export default function AdminDashboard() {
  const navigate = useNavigate();
  const [elections, setElections] = useState([]);
  const [selectedElection, setSelectedElection] = useState(null);
  const [electionDetail, setElectionDetail] = useState(null);
  const [voterStatus, setVoterStatus] = useState([]);
  const [results, setResults] = useState(null);
  const [audit, setAudit] = useState(null);
  const [tab, setTab] = useState('elections');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [createOpen, setCreateOpen] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');
  const [newCandidates, setNewCandidates] = useState('');

  useEffect(() => {
    if (!localStorage.getItem('adminToken')) navigate('/admin/login');
    else adminApi.listElections().then(setElections).catch(() => setElections([]));
  }, [navigate]);

  function loadElections() {
    adminApi.listElections().then(setElections).catch(() => setElections([]));
  }

  useEffect(() => {
    if (!selectedElection) {
      setElectionDetail(null);
      setVoterStatus([]);
      setResults(null);
      setAudit(null);
      return;
    }
    adminApi.getElection(selectedElection.id).then(setElectionDetail).catch(() => setElectionDetail(null));
    adminApi.votersStatus(selectedElection.id).then(setVoterStatus).catch(() => setVoterStatus([]));
    adminApi.results(selectedElection.id).then(setResults).catch(() => setResults(null));
    adminApi.blockchainAudit(selectedElection.id).then(setAudit).catch(() => setAudit(null));
  }, [selectedElection]);

  function handleStart() {
    if (!selectedElection) return;
    setLoading(true);
    setError('');
    adminApi.startElection(selectedElection.id).then(() => {
      loadElections();
      setSelectedElection(Object.assign({}, selectedElection, { status: 'STARTED' }));
    }).catch((e) => setError(e.detail || e.message)).finally(() => setLoading(false));
  }
  function handlePause() {
    if (!selectedElection) return;
    setLoading(true);
    setError('');
    adminApi.pauseElection(selectedElection.id).then(() => {
      loadElections();
      setSelectedElection(Object.assign({}, selectedElection, { status: 'PAUSED' }));
    }).catch((e) => setError(e.detail || e.message)).finally(() => setLoading(false));
  }
  function handleEnd() {
    if (!selectedElection) return;
    setLoading(true);
    setError('');
    adminApi.endElection(selectedElection.id).then(() => {
      loadElections();
      setSelectedElection(Object.assign({}, selectedElection, { status: 'ENDED' }));
    }).catch((e) => setError(e.detail || e.message)).finally(() => setLoading(false));
  }

  function handleCreateElection(e) {
    e.preventDefault();
    setError('');
    const lines = newCandidates.split('\n').filter(Boolean);
    const candidates = lines.map((name, i) => ({ name: name.trim(), order_index: i }));
    adminApi.createElection({ title: newTitle, description: newDesc || undefined, candidates }).then(() => {
      setCreateOpen(false);
      setNewTitle('');
      setNewDesc('');
      setNewCandidates('');
      loadElections();
    }).catch((e) => setError(e.detail || e.message));
  }

  let chartData = null;
  let barData = null;
  if (results && results.by_candidate && results.by_candidate.length > 0) {
    chartData = {
      labels: results.by_candidate.map((c) => c.name),
      datasets: [{ data: results.by_candidate.map((c) => c.votes), backgroundColor: ['#3b82f6', '#22c55e', '#eab308', '#ef4444', '#8b5cf6'], borderWidth: 0 }],
    };
    barData = {
      labels: results.by_candidate.map((c) => c.name),
      datasets: [{ label: 'Votes', data: results.by_candidate.map((c) => c.votes), backgroundColor: 'rgba(59,130,246,0.8)' }],
    };
  }

  return (
    <div className="admin-dashboard">
      <div className="dashboard-header">
        <h1>Admin Dashboard</h1>
        <button type="button" className="btn btn-primary" onClick={() => setCreateOpen(true)}>Create election</button>
      </div>

      {createOpen && (
        <div className="modal">
          <form onSubmit={handleCreateElection} className="modal-content">
            <h2>Create election</h2>
            <label>Title</label>
            <input value={newTitle} onChange={(e) => setNewTitle(e.target.value)} required />
            <label>Description (optional)</label>
            <input value={newDesc} onChange={(e) => setNewDesc(e.target.value)} />
            <label>Candidates (one per line)</label>
            <textarea value={newCandidates} onChange={(e) => setNewCandidates(e.target.value)} rows={5} />
            {error && <p className="auth-error">{error}</p>}
            <div className="modal-actions">
              <button type="submit" className="btn btn-primary">Create</button>
              <button type="button" className="btn" onClick={() => setCreateOpen(false)}>Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div className="tabs" role="tablist">
        <button type="button" role="tab" aria-selected={tab === 'elections'} onClick={() => setTab('elections')}>Elections</button>
        <button type="button" role="tab" aria-selected={tab === 'voters'} onClick={() => setTab('voters')}>Voters</button>
        <button type="button" role="tab" aria-selected={tab === 'results'} onClick={() => setTab('results')}>Results</button>
        <button type="button" role="tab" aria-selected={tab === 'blockchain'} onClick={() => setTab('blockchain')}>Blockchain audit</button>
      </div>

      <div className="election-select">
        <label>Select election</label>
        <select
          value={selectedElection ? selectedElection.id : ''}
          onChange={(e) => {
            const id = Number(e.target.value);
            setSelectedElection(elections.find((x) => x.id === id) || null);
          }}
        >
          <option value="">-- Select --</option>
          {elections.map((e) => (
            <option key={e.id} value={e.id}>{e.title} ({e.status})</option>
          ))}
        </select>
      </div>

      {selectedElection && (
        <div className="lifecycle">
          <h3>Election lifecycle</h3>
          <p>Status: <strong>{selectedElection.status}</strong></p>
          {error && <p className="auth-error">{error}</p>}
          <div className="lifecycle-buttons">
            {(selectedElection.status === 'CREATED' || selectedElection.status === 'PAUSED') && (
              <button type="button" className="btn btn-primary" onClick={handleStart} disabled={loading}>Start</button>
            )}
            {selectedElection.status === 'STARTED' && (
              <button type="button" className="btn" onClick={handlePause} disabled={loading}>Pause</button>
            )}
            {(selectedElection.status === 'STARTED' || selectedElection.status === 'PAUSED') && (
              <button type="button" className="btn" onClick={handleEnd} disabled={loading}>End</button>
            )}
          </div>
        </div>
      )}

      {tab === 'voters' && selectedElection && (
        <section className="section">
          <h2>Voter list and voting status</h2>
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Voted</th>
                <th>Voted at</th>
              </tr>
            </thead>
            <tbody>
              {voterStatus.map((s) => (
                <tr key={s.voter_id}>
                  <td>{s.name}</td>
                  <td>{s.has_voted ? 'Yes' : 'No'}</td>
                  <td>{s.voted_at ? new Date(s.voted_at).toLocaleString() : '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {voterStatus.length === 0 && <p className="muted">No voters or no status data.</p>}
        </section>
      )}

      {tab === 'results' && selectedElection && (
        <section className="section">
          <h2>Real-time vote counts</h2>
          {results && (
            <>
              <p>Total votes: <strong>{results.total_votes}</strong></p>
              {chartData && <div className="chart-wrap"><Doughnut data={chartData} options={{ responsive: true }} /></div>}
              {barData && <div className="chart-wrap"><Bar data={barData} options={{ responsive: true, scales: { y: { beginAtZero: true } } }} /></div>}
              <ul className="results-list">
                {results.by_candidate.map((c) => (
                  <li key={c.candidate_id}><strong>{c.name}</strong>: {c.votes} votes</li>
                ))}
              </ul>
            </>
          )}
          {!results && <p className="muted">No votes yet.</p>}
        </section>
      )}

      {tab === 'blockchain' && selectedElection && (
        <section className="section">
          <h2>Blockchain integrity</h2>
          {audit && (
            <>
              <p className={'audit-status ' + (audit.valid ? 'valid' : 'compromised')}>
                Status: <strong>{audit.status}</strong> ({audit.total_blocks} blocks)
              </p>
              {audit.compromised_index != null && <p className="auth-error">First compromised block index: {audit.compromised_index}</p>}
              <div className="chain-list">
                {audit.blocks.map((b) => (
                  <div key={b.block_index} className={'block-item ' + (b.valid ? '' : 'invalid')}>
                    <span>Block #{b.block_index}</span>
                    <code>prev: {b.previous_hash.slice(0, 16)}...</code>
                    <code>hash: {b.current_hash.slice(0, 16)}...</code>
                    {!b.valid && <span className="badge">TAMPERED</span>}
                  </div>
                ))}
              </div>
            </>
          )}
          {!audit && <p className="muted">No blocks for this election.</p>}
        </section>
      )}

      {tab === 'elections' && (
        <section className="section">
          <h2>Elections</h2>
          <ul className="election-list-simple">
            {elections.map((e) => (
              <li key={e.id}><strong>{e.title}</strong> - {e.status}</li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
