const BACKEND_URL = 'http://127.0.0.1:8000';
const BASE = import.meta.env.DEV ? '/api' : BACKEND_URL;

function getToken() {
  const admin = localStorage.getItem('adminToken');
  const voter = localStorage.getItem('voterToken');
  return admin || voter || null;
}

function backendDownMessage() {
  return 'Backend not reachable. In a terminal: 1) cd backend  2) uvicorn app.main:app --reload --port 8000';
}

async function doFetch(url, options, headers) {
  return fetch(url, Object.assign({}, options, { headers }));
}

export async function request(path, options) {
  options = options || {};
  const headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
  const token = getToken();
  if (token) headers['Authorization'] = 'Bearer ' + token;

  let res;
  let url = BASE + path;
  try {
    res = await doFetch(url, options, headers);
  } catch (e) {
    if (import.meta.env.DEV && url.startsWith('/api')) {
      try {
        res = await doFetch(BACKEND_URL + path, options, headers);
      } catch (e2) {
        const err = new Error(backendDownMessage());
        err.status = 0;
        err.isBackendDown = true;
        throw err;
      }
    } else {
      const err = new Error(backendDownMessage());
      err.status = 0;
      err.isBackendDown = true;
      throw err;
    }
  }

  let data = null;
  try {
    data = await res.json();
  } catch (_) {}
  if (!res.ok) {
    const isServerDown = res.status === 502 || res.status === 503 || res.status === 504;
    const defaultMsg = isServerDown ? backendDownMessage() : (res.statusText || 'Request failed');
    const detailMsg = data && data.detail
      ? (Array.isArray(data.detail) ? data.detail.map(function (d) { return d.msg || d; }).join(', ') : data.detail)
      : defaultMsg;
    const err = new Error(detailMsg);
    err.status = res.status;
    err.detail = data && data.detail;
    err.isBackendDown = isServerDown;
    throw err;
  }
  return data;
}

export const adminApi = {
  login: (username, password) => request('/admin/login', { method: 'POST', body: JSON.stringify({ username, password }) }),
  createElection: (body) => request('/admin/election/create', { method: 'POST', body: JSON.stringify(body) }),
  listElections: () => request('/admin/elections'),
  getElection: (id) => request('/admin/election/' + id),
  startElection: (electionId) => request('/admin/election/start', { method: 'POST', body: JSON.stringify({ election_id: electionId }) }),
  pauseElection: (electionId) => request('/admin/election/pause', { method: 'POST', body: JSON.stringify({ election_id: electionId }) }),
  endElection: (electionId) => request('/admin/election/end', { method: 'POST', body: JSON.stringify({ election_id: electionId }) }),
  addCandidate: (electionId, body) => request('/admin/election/' + electionId + '/candidate', { method: 'POST', body: JSON.stringify(body) }),
  removeCandidate: (electionId, candidateId) => request('/admin/election/' + electionId + '/candidate/' + candidateId, { method: 'DELETE' }),
  listVoters: (electionId) => request('/admin/voters' + (electionId ? '?election_id=' + electionId : '')),
  votersStatus: (electionId) => request('/admin/voters/status?election_id=' + electionId),
  results: (electionId) => request('/admin/results?election_id=' + electionId),
  blockchainAudit: (electionId) => request('/admin/blockchain/audit?election_id=' + electionId),
};

export const voterApi = {
  register: (body) => request('/voter/register', { method: 'POST', body: JSON.stringify(body) }),
  login: (govId, password) => request('/voter/login', { method: 'POST', body: JSON.stringify({ gov_id: govId, password }) }),
  verifyFace: (faceImageBase64) => request('/voter/verify-face', { method: 'POST', body: JSON.stringify({ face_image_base64: faceImageBase64 }) }),
  listElections: () => request('/voter/elections'),
  getCandidates: (electionId) => request('/voter/election/' + electionId + '/candidates'),
  vote: (electionId, candidateId) => request('/voter/vote', { method: 'POST', body: JSON.stringify({ election_id: electionId, candidate_id: candidateId }) }),
};

export const publicApi = {
  listElections: () => request('/public/elections'),
  results: (electionId) => request('/public/results/' + electionId),
  blockchain: (electionId) => request('/public/blockchain/' + electionId),
};
