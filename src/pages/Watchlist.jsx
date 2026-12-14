
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bookmark,
  Trash2,
  Loader2,
  RefreshCw,
  Star,
} from 'lucide-react';

import {
  getWatchlist,
  updateWatchlistStatus,
  removeFromWatchlist,
} from '../api/watchlist';

import { FALLBACK_IMAGE } from '../data/mockData';

const STATUSES = [
  'ALL',
  'PLANNING',
  'WATCHING',
  'COMPLETED',
  'DROPPED',
];

export function Watchlist() {
  const [items, setItems] = useState([]);
  const [filter, setFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [updatingId, setUpdatingId] = useState(null);

  async function loadWatchlist() {
    setLoading(true);
    setError('');

    try {
      const data = await getWatchlist();
      setItems(data);
    } catch (err) {
      setError(err.message || 'Unable to load watchlist.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadWatchlist();
  }, []);

  async function changeStatus(animeId, status) {
    setUpdatingId(animeId);
    setError('');

    try {
      const updated = await updateWatchlistStatus(animeId, status);

      setItems((previous) =>
        previous.map((item) =>
          item.anime_id === animeId ? updated : item
        )
      );
    } catch (err) {
      setError(err.message || 'Unable to update status.');
    } finally {
      setUpdatingId(null);
    }
  }

  async function removeAnime(animeId) {
    const confirmed = window.confirm(
      'Remove this anime from your watchlist?'
    );

    if (!confirmed) return;

    setUpdatingId(animeId);
    setError('');

    try {
      await removeFromWatchlist(animeId);

      setItems((previous) =>
        previous.filter((item) => item.anime_id !== animeId)
      );
    } catch (err) {
      setError(err.message || 'Unable to remove anime.');
    } finally {
      setUpdatingId(null);
    }
  }

  const filteredItems =
    filter === 'ALL'
      ? items
      : items.filter((item) => item.status === filter);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-900">
            My Watchlist
          </h2>
          <p className="text-sm text-slate-500 mt-1">
            Organize and track your anime journey.
          </p>
        </div>

        <button
          onClick={loadWatchlist}
          disabled={loading}
          className="flex items-center justify-center gap-2 px-3 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-white"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[
          { label: 'Total', value: items.length },
          {
            label: 'Planning',
            value: items.filter((x) => x.status === 'PLANNING').length,
          },
          {
            label: 'Watching',
            value: items.filter((x) => x.status === 'WATCHING').length,
          },
          {
            label: 'Completed',
            value: items.filter((x) => x.status === 'COMPLETED').length,
          },
        ].map((stat) => (
          <div
            key={stat.label}
            className="bg-white border border-slate-200 rounded-xl p-4"
          >
            <p className="text-xs text-slate-500">{stat.label}</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {stat.value}
            </p>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap gap-2">
        {STATUSES.map((status) => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            className={`px-3 py-2 rounded-lg text-xs font-semibold transition-colors ${
              filter === status
                ? 'bg-indigo-600 text-white'
                : 'bg-white border border-slate-200 text-slate-600 hover:border-indigo-300'
            }`}
          >
            {status === 'ALL' ? 'All Anime' : status}
          </button>
        ))}
      </div>

      {error && (
        <div className="flex items-center justify-between gap-3 p-3 rounded-lg bg-red-50 text-red-700 text-sm">
          <span>{error}</span>
          <button
            onClick={() => setError('')}
            className="font-semibold"
          >
            Dismiss
          </button>
        </div>
      )}

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="w-7 h-7 text-indigo-600 animate-spin" />
        </div>
      ) : filteredItems.length === 0 ? (
        <div className="bg-white border border-slate-200 rounded-xl py-16 px-6 text-center">
          <Bookmark className="w-10 h-10 text-slate-300 mx-auto mb-3" />

          <h3 className="font-semibold text-slate-800">
            {items.length === 0
              ? 'Your watchlist is empty'
              : 'No anime in this category'}
          </h3>

          <p className="text-sm text-slate-500 mt-2">
            {items.length === 0
              ? 'Explore anime and add your favourites here.'
              : 'Try selecting another status filter.'}
          </p>

          <Link
            to="/explore"
            className="inline-block mt-4 px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700"
          >
            Explore Anime
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
          {filteredItems.map((item) => (
            <article
              key={item.id}
              className="bg-white border border-slate-200 rounded-xl p-3 flex gap-3 min-w-0"
            >
              <Link
                to={`/anime/${item.anime_id}`}
                className="shrink-0"
              >
                <img
                  src={item.image_url || FALLBACK_IMAGE}
                  alt={item.title}
                  onError={(event) => {
                    event.currentTarget.src = FALLBACK_IMAGE;
                  }}
                  className="w-24 h-32 object-cover rounded-lg"
                />
              </Link>

              <div className="flex-1 min-w-0 flex flex-col">
                <Link
                  to={`/anime/${item.anime_id}`}
                  className="font-semibold text-sm text-slate-800 hover:text-indigo-600 line-clamp-2"
                >
                  {item.title}
                </Link>

                <div className="flex items-center gap-1 text-xs text-slate-500 mt-2">
                  <Star className="w-3 h-3 text-amber-500 fill-amber-500" />
                  {item.score != null
                    ? Number(item.score).toFixed(1)
                    : 'N/A'}
                </div>

                <div className="mt-auto pt-3 space-y-2">
                  <select
                    value={item.status}
                    disabled={updatingId === item.anime_id}
                    onChange={(event) =>
                      changeStatus(item.anime_id, event.target.value)
                    }
                    className="w-full text-xs border border-slate-200 rounded-lg px-2 py-2 bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  >
                    {STATUSES.filter((s) => s !== 'ALL').map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>

                  <button
                    onClick={() => removeAnime(item.anime_id)}
                    disabled={updatingId === item.anime_id}
                    className="flex items-center justify-center gap-1 w-full text-xs text-red-600 hover:bg-red-50 rounded-lg py-1.5 disabled:opacity-50"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Remove
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
