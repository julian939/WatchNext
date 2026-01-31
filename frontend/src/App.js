import React, { useState, useEffect } from 'react';
import './App.css';

const API_URL = 'https://22klvfus6a.execute-api.eu-central-1.amazonaws.com';

function App() {
  const [history, setHistory] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [title, setTitle] = useState('');
  const [type, setType] = useState('movie');
  const [rating, setRating] = useState(7);
  const [genre, setGenre] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    const res = await fetch(`${API_URL}/history?userId=default`);
    const data = await res.json();
    setHistory(data.items || []);
  };

  const addToHistory = async (e) => {
    e.preventDefault();
    await fetch(`${API_URL}/history`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, type, rating, userId: 'default' })
    });
    setTitle('');
    fetchHistory();
  };

  const deleteFromHistory = async (itemId) => {
    await fetch(`${API_URL}/history?userId=default&itemId=${encodeURIComponent(itemId)}`, {
      method: 'DELETE'
    });
    fetchHistory();
  };

  const getRecommendations = async () => {
    setLoading(true);
    const res = await fetch(`${API_URL}/recommend`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ userId: 'default', genre })
    });
    const data = await res.json();
    setRecommendations(data);
    setLoading(false);
  };

  return (
    <div className="app">
      <h1>WatchNext</h1>
      <p className="subtitle">KI-gestützte Film- und Serienempfehlungen</p>

      <div className="container">
        <div className="section">
          <h2>Film/Serie hinzufügen</h2>
          <form onSubmit={addToHistory}>
            <input
              type="text"
              placeholder="Titel"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
            <select value={type} onChange={(e) => setType(e.target.value)}>
              <option value="movie">Film</option>
              <option value="series">Serie</option>
            </select>
            <input
              type="number"
              min="1"
              max="10"
              value={rating}
              onChange={(e) => setRating(Number(e.target.value))}
            />
            <button type="submit">Hinzufügen</button>
          </form>
        </div>

        <div className="section">
          <h2>Meine Watch-History</h2>
          {history.length === 0 ? (
            <p>Noch keine Einträge</p>
          ) : (
            <ul>
              {history.map((item, i) => (
                <li key={i}>
                  {item.title} ({item.type}) - {item.rating}/10
                  <button className="delete-btn" onClick={() => deleteFromHistory(item.itemId)}>×</button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="section">
          <h2>Empfehlungen holen</h2>
          <input
            type="text"
            placeholder="Genre (optional)"
            value={genre}
            onChange={(e) => setGenre(e.target.value)}
          />
          <button onClick={getRecommendations} disabled={loading || history.length === 0}>
            {loading ? 'Lädt...' : 'Empfehlungen generieren'}
          </button>

          {recommendations.length > 0 && (
            <div className="recommendations">
              <h3>Empfehlungen für dich:</h3>
              {recommendations.map((rec, i) => (
                <div key={i} className="rec-card">
                  <strong>{rec.title}</strong> ({rec.type})
                  <p>{rec.reason}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;