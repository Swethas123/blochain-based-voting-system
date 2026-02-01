import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { voterApi } from '../api/client';
import './VotingScreen.css';

export default function VotingScreen() {
  const navigate = useNavigate();
  const [elections, setElections] = useState([]);
  const [selectedElection, setSelectedElection] = useState(null);
  const [candidates, setCandidates] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState('');
  const [voiceMode, setVoiceMode] = useState(false);

  useEffect(() => {
    if (!localStorage.getItem('voterToken')) { navigate('/voter/login'); return; }
    voterApi.listElections().then(setElections).catch(() => setElections([]));
  }, [navigate]);

  useEffect(() => {
    if (!selectedElection) { setCandidates([]); setSelectedCandidate(null); return; }
    voterApi.getCandidates(selectedElection.id).then(setCandidates).catch(() => setCandidates([]));
  }, [selectedElection]);

  function handleVote() {
    if (!selectedElection || !selectedCandidate) return;
    setConfirming(true);
    setError('');
    voterApi.vote(selectedElection.id, selectedCandidate.id)
      .then(() => {
        localStorage.removeItem('voterToken');
        navigate('/voter/confirm', { state: { candidateName: selectedCandidate.name } });
      })
      .catch((err) => {
        setError(err.detail || err.message || 'Vote failed');
        setConfirming(false);
      });
  }

  return (
    <div className="voting-screen">
      <h1>Cast Your Vote</h1>
      <p className="voting-desc">Each voter can vote only once. After voting you are permanently locked for this election.</p>

      <section className="accessibility-bar" aria-label="Accessibility options">
        <label className="toggle-label">
          <input type="checkbox" checked={voiceMode} onChange={(e) => setVoiceMode(e.target.checked)} />
          Voice-guided mode (UI logic; screen reader friendly)
        </label>
      </section>

      {elections.length === 0 && (
        <p className="no-elections">No elections are currently open for voting.</p>
      )}

      {elections.length > 0 && (
        <>
          <section aria-labelledby="election-heading">
            <h2 id="election-heading">Select election</h2>
            <div className="election-list" role="list">
              {elections.map((e) => (
                <button
                  key={e.id}
                  type="button"
                  className={`election-card ${selectedElection && selectedElection.id === e.id ? 'selected' : ''}`}
                  onClick={() => setSelectedElection(e)}
                  role="listitem"
                  aria-pressed={selectedElection && selectedElection.id === e.id}
                >
                  <strong>{e.title}</strong>
                  {e.description && <span className="muted">{e.description}</span>}
                </button>
              ))}
            </div>
          </section>

          {selectedElection && (
            <section aria-labelledby="candidate-heading">
              <h2 id="candidate-heading">Select candidate (symbol/number for accessibility)</h2>
              <div className="candidate-list" role="list">
                {candidates.map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    className={`candidate-card large-touch ${selectedCandidate && selectedCandidate.id === c.id ? 'selected' : ''}`}
                    onClick={() => setSelectedCandidate(c)}
                    role="listitem"
                    aria-pressed={selectedCandidate && selectedCandidate.id === c.id}
                    aria-label={`Candidate ${c.name}${c.symbol_or_number ? ', symbol ' + c.symbol_or_number : ''}`}
                  >
                    {c.symbol_or_number && <span className="symbol">{c.symbol_or_number}</span>}
                    <strong>{c.name}</strong>
                    {c.party_or_independent && <span className="muted">{c.party_or_independent}</span>}
                  </button>
                ))}
              </div>
            </section>
          )}

          {selectedCandidate && (
            <section className="confirm-section">
              <p className="confirm-text">You selected: <strong>{selectedCandidate.name}</strong>. Confirm vote?</p>
              {error && <p className="auth-error" role="alert">{error}</p>}
              <button
                type="button"
                className="btn btn-primary large-touch"
                onClick={handleVote}
                disabled={confirming}
                aria-label="Confirm vote"
              >
                {confirming ? 'Recording vote...' : 'Confirm vote'}
              </button>
            </section>
          )}
        </>
      )}

      <p className="footer-note">Fully visual UI for hearing-impaired; keyboard and large-button navigation supported.</p>
    </div>
  );
}
