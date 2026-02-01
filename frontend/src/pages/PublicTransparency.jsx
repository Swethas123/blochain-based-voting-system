import { useState, useEffect } from 'react';
import { publicApi } from '../api/client';
import './PublicTransparency.css';

export default function PublicTransparency() {
  const [elections, setElections] = useState([]);
  const [selectedElection, setSelectedElection] = useState(null);
  const [results, setResults] = useState(null);
  const [chain, setChain] = useState(null);
  const [backendError, setBackendError] = useState(null);

  useEffect(() => {
    setBackendError(null);
    publicApi.listElections()
      .then((list) => { setElections(list); setBackendError(null); })
      .catch((err) => {
        setElections([]);
        setBackendError(err && err.message ? err.message : 'Cannot load data. Is the backend running?');
      });
  }, []);

  useEffect(() => {
    if (!selectedElection) {
      setResults(null);
      setChain(null);
      return;
    }
    publicApi.results(selectedElection.id).then(setResults).catch(() => setResults(null));
    publicApi.blockchain(selectedElection.id).then(setChain).catch(() => setChain(null));
  }, [selectedElection]);

  return (
    <div className="public-page">
      <h1>Public Transparency</h1>
      <p className="public-desc">Read-only view of results and blockchain hash chain. No login required.</p>

      {backendError && (
        <div className="backend-error-banner" role="alert">
          <strong>Backend unavailable</strong>
          <p>{backendError}</p>
          <p className="backend-hint">From project root: <code>cd backend && uvicorn app.main:app --reload --port 8000</code></p>
        </div>
      )}

      <div className="election-select">
        <label htmlFor="pub-election">Select election</label>
        <select
          id="pub-election"
          value={selectedElection ? selectedElection.id : ''}
          onChange={(e) => {
            const id = e.target.value;
            setSelectedElection(elections.find((x) => String(x.id) === id) || null);
          }}
        >
          <option value="">-- Select --</option>
          {elections.map((e) => (
            <option key={e.id} value={e.id}>{e.title} ({e.status})</option>
          ))}
        </select>
      </div>

      {selectedElection && (
        <>
          <section className="results-section" aria-labelledby="results-heading">
            <h2 id="results-heading">Results</h2>
            {results && (
              <div className="results-box">
                <p>Total votes: <strong>{results.total_votes}</strong></p>
                <ul className="results-list">
                  {results.by_candidate.map((c) => (
                    <li key={c.candidate_id}>
                      <strong>{c.name}</strong>
                      {c.symbol_or_number && <span className="symbol"> ({c.symbol_or_number})</span>}
                      : {c.votes} votes
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {!results && <p className="muted">No results for this election.</p>}
          </section>

          <section className="chain-section" aria-labelledby="chain-heading">
            <h2 id="chain-heading">Blockchain hash chain</h2>
            {chain && (
              <div className="chain-box">
                <p className={`chain-status ${chain.chain_valid ? 'valid' : 'compromised'}`}>
                  Chain status: <strong>{chain.status}</strong> ({chain.total_blocks} blocks)
                </p>
                <div className="chain-list">
                  {chain.chain.map((b) => (
                    <div key={b.block_index} className="chain-block">
                      <span>Block #{b.block_index}</span>
                      <code>prev: {b.previous_hash}</code>
                      <code>hash: {b.current_hash}</code>
                      <span className="time">{b.timestamp}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {!chain && <p className="muted">No blockchain data.</p>}
          </section>
        </>
      )}

      {!backendError && elections.length === 0 && !selectedElection && (
        <p className="muted">No elections available.</p>
      )}
    </div>
  );
}
