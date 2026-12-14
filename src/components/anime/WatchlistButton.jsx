
import React, { useState } from 'react';
import { BookmarkPlus, Check, Loader2 } from 'lucide-react';
import { useLocation, useNavigate } from 'react-router-dom';

import { useAuth } from '../../context/AuthContext';
import { addToWatchlist } from '../../api/watchlist';

export function WatchlistButton({ animeId, compact = false }) {
  const { user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [loading, setLoading] = useState(false);
  const [added, setAdded] = useState(false);
  const [error, setError] = useState('');

  async function handleAdd(event) {
    event.stopPropagation();
    setError('');

    if (!user) {
      navigate('/login', {
        state: { from: location },
      });
      return;
    }

    setLoading(true);

    try {
      await addToWatchlist(animeId);
      setAdded(true);
    } catch (err) {
      setError(
        err.message.includes('409')
          ? 'Already in your watchlist'
          : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col gap-1">
      <button
        type="button"
        onClick={handleAdd}
        disabled={loading || added}
        title={error || (added ? 'Added to watchlist' : 'Add to watchlist')}
        className={`inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors
          ${compact ? 'px-2.5 py-2 text-xs' : 'px-4 py-2.5 text-sm'}
          ${added
            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
            : 'bg-indigo-600 text-white hover:bg-indigo-700'}
          disabled:opacity-70`}
      >
        {loading ? (
          <Loader2 className="w-4 h-4 animate-spin" />
        ) : added ? (
          <Check className="w-4 h-4" />
        ) : (
          <BookmarkPlus className="w-4 h-4" />
        )}

        {compact
          ? added ? 'Added' : 'Add'
          : added ? 'Added to Watchlist' : 'Add to Watchlist'}
      </button>

      {error && (
        <p className="text-xs text-red-600">
          {error}
        </p>
      )}
    </div>
  );
}
