import { useState, useRef } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { voterApi } from '../api/client';
import './Auth.css';
import './VoterRegister.css';

export default function VoterRegister() {
  const navigate = useNavigate();
  const fileRef = useRef(null);
  const [name, setName] = useState('');
  const [govId, setGovId] = useState('');
  const [password, setPassword] = useState('');
  const [faceFile, setFaceFile] = useState(null);
  const [facePreview, setFacePreview] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  function onFileChange(e) {
    const f = e.target.files && e.target.files[0];
    if (!f) return;
    setFaceFile(f);
    const r = new FileReader();
    r.onload = () => setFacePreview(r.result);
    r.readAsDataURL(f);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    if (!faceFile) { setError('Please upload your face image'); return; }
    setLoading(true);
    try {
      const base64 = facePreview.split(',')[1];
      if (!base64) throw new Error('Invalid image');
      await voterApi.register({ name, gov_id: govId, password, face_image_base64: base64 });
      navigate('/voter/login');
    } catch (err) {
      setError(err.detail || err.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page voter-register">
      <h1>Voter Registration</h1>
      <p className="auth-desc">Name, Government ID (Aadhaar-like, demo only), password, and face image. We store only a hash of your face—never the image.</p>
      <form onSubmit={handleSubmit} className="auth-form">
        <label htmlFor="reg-name">Full name</label>
        <input id="reg-name" type="text" value={name} onChange={(e) => setName(e.target.value)} required disabled={loading} />
        <label htmlFor="reg-govid">Government ID</label>
        <input id="reg-govid" type="text" value={govId} onChange={(e) => setGovId(e.target.value)} required disabled={loading} placeholder="e.g. 123456789012" />
        <label htmlFor="reg-password">Password (min 6)</label>
        <input id="reg-password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} minLength={6} required disabled={loading} />
        <label htmlFor="reg-face">Face image (we store only hash)</label>
        <input
          id="reg-face"
          type="file"
          accept="image/*"
          ref={fileRef}
          onChange={onFileChange}
          disabled={loading}
          aria-describedby="reg-face-desc"
        />
        <span id="reg-face-desc" className="help">MVP: exact same image required at login for verification.</span>
        {facePreview && <img src={facePreview} alt="Preview" className="face-preview" />}
        {error && <p className="auth-error" role="alert">{error}</p>}
        <button type="submit" disabled={loading} className="btn btn-primary">Register</button>
      </form>
      <p><Link to="/voter/login">Already registered? Log in</Link></p>
    </div>
  );
}
