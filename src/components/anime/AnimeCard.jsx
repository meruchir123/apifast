
import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Star, Users } from 'lucide-react';

import { Badge } from '../common/Badge';
import { FALLBACK_IMAGE } from '../../data/mockData';
import { WatchlistButton } from './WatchlistButton';

export function AnimeCard({ anime, compact = false }) {
  const navigate = useNavigate();

  function openAnime() {
    navigate(`/anime/${anime.id}`);
  }

  return (
    <article
      className="group bg-white rounded-xl border border-slate-200 overflow-hidden hover:border-indigo-300 hover:shadow-lg transition-all duration-200 flex flex-col"
    >
      <div
        className="relative overflow-hidden shrink-0 cursor-pointer"
        onClick={openAnime}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === 'Enter' && openAnime()}
      >
        <img
          src={anime.imageUrl || FALLBACK_IMAGE}
          alt={`${anime.title} poster`}
          className={`w-full object-cover group-hover:scale-105 transition-transform duration-300 ${
            compact ? 'h-44' : 'h-56'
          }`}
          onError={(e) => {
            e.currentTarget.src = FALLBACK_IMAGE;
          }}
          loading="lazy"
        />

        <div className="absolute top-2 right-2 bg-black/70 backdrop-blur-sm text-white text-xs font-bold px-2 py-0.5 rounded-full flex items-center gap-1">
          <Star className="w-2.5 h-2.5 text-amber-400 fill-amber-400" />
          {anime.score != null ? Number(anime.score).toFixed(1) : 'N/A'}
        </div>

        {anime.rank != null && anime.rank <= 20 && (
          <div className="absolute top-2 left-2 bg-indigo-600 text-white text-[10px] font-bold px-1.5 py-0.5 rounded-full">
            #{anime.rank}
          </div>
        )}
      </div>

      <div className="p-3 flex flex-col flex-1 min-h-0">
        <h3
          onClick={openAnime}
          className="text-sm font-semibold text-slate-800 line-clamp-2 leading-snug mb-1.5 cursor-pointer hover:text-indigo-600"
        >
          {anime.title}
        </h3>

        <div className="flex flex-wrap gap-1 mb-3">
          {(anime.genres || []).slice(0, 2).map((genre) => (
            <Badge key={genre} size="sm" variant="default">
              {genre}
            </Badge>
          ))}
        </div>

        <div className="mt-auto flex items-center justify-between text-xs text-slate-400 mb-3">
          <div className="flex items-center gap-1">
            <Users className="w-3 h-3" />
            <span>{((anime.members || 0) / 1000).toFixed(0)}K</span>
          </div>

          {anime.episodes && <span>{anime.episodes} ep</span>}
        </div>

        <WatchlistButton animeId={anime.id} compact />
      </div>
    </article>
  );
}
