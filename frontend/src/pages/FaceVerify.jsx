import { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { voterApi } from '../api/client';
import './Auth.css';
import './VoterRegister.css';

export default function FaceVerify() {
  const navigate = useNavigate();
  const fileRef = useRef(null);
  const [faceFile, setFaceFile] = useState(null);
  const [facePreview, setFacePreview] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!localStorage.getItem('voterToken')) navigate('/voter/login');
  }, [navigate]);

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
      await voterApi.verifyFace(base64);
      navigate('/voter/vote');
    } catch (err) {
      setError(err.detail || err.message || 'Face verification failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page voter-register">
      <h1>Face Verification</h1>
      <p className="auth-desc">Re-upload your face image to verify identity. We match only the hash—no image is stored.</p>
      <form onSubmit={handleSubmit} className="auth-form">
        <label htmlFor="verify-face">Face image</label>
        <input
          id="verify-face"
          type="file"
          accept="image/*"
          ref={fileRef}
          onChange={onFileChange}
          disabled={loading}
        />
        {facePreview && <img src={facePreview} alt="Preview" className="face-preview" />}
        {error && <p className="auth-error" role="alert">{error}</p>}
        <button type="submit" disabled={loading} className="btn btn-primary">Verify and continue</button>
      </form>
    </div>
  );
}
