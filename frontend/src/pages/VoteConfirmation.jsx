import { useLocation, Link } from 'react-router-dom';
import './VoteConfirmation.css';

export default function VoteConfirmation() {
  const location = useLocation();
  const candidateName = location.state && location.state.candidateName;

  return (
    <div className="vote-confirmation">
      <h1>Vote Recorded</h1>
      <div className="confirmation-box" role="status" aria-live="polite">
        <p>Your vote has been recorded on the blockchain.</p>
        {candidateName && <p>You voted for: <strong>{candidateName}</strong>.</p>}
        <p className="audio-note">Audio confirmation: In assisted/voice mode, a spoken confirmation would play here.</p>
      </div>
      <p><Link to="/public" className="btn btn-primary">View public results</Link></p>
    </div>
  );
}
