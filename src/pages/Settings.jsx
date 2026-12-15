
import React, { useState, useEffect } from 'react';
import { CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { Button } from '../components/common/Button';
import { Badge } from '../components/common/Badge';
import { useAuth } from '../context/AuthContext';

function SettingsSection({ title, children }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
      <div className="px-5 py-4 border-b border-slate-100">
        <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
      </div>
      <div className="p-5">{children}</div>
    </div>
  );
}

function ToggleSwitch({ enabled, onToggle, label }) {
  return (
    <label className="flex items-center justify-between cursor-pointer group">
      <span className="text-sm text-slate-600 group-hover:text-slate-800 transition-colors">
        {label}
      </span>
      <button
        type="button"
        role="switch"
        aria-checked={enabled}
        onClick={onToggle}
        className={`relative inline-flex h-5 w-9 shrink-0 rounded-full border-2 border-transparent transition-colors duration-200 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
          enabled ? 'bg-indigo-600' : 'bg-slate-200'
        }`}
      >
        <span
          className={`pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white shadow-md transition duration-200 ${
            enabled ? 'translate-x-4' : 'translate-x-0'
          }`}
        />
      </button>
    </label>
  );
}

export function Settings() {
  const { user, updateProfile } = useAuth();
  const [apiStatus, setApiStatus] = useState({
  backend: 'checking',
  database: 'checking',
});

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');
  const [saveError, setSaveError] = useState('');

  const [notifications, setNotifications] = useState({
    reviews: true,
    pipeline: true,
    recommendations: false,
  });

  const [theme, setTheme] = useState('light');

  useEffect(() => {
    setFullName(user?.full_name || '');
  }, [user?.full_name]);

  useEffect(() => {
  let active = true;

  async function checkApiHealth() {
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || '';

      const response = await fetch(`${baseUrl}/health`);

      if (!response.ok) {
        throw new Error('Backend unavailable');
      }

      const data = await response.json();

      if (active) {
        setApiStatus({
          backend: data.status === 'healthy' ? 'operational' : 'unavailable',
          database: data.database ? 'connected' : 'unavailable',
        });
      }
    } catch {
      if (active) {
        setApiStatus({
          backend: 'unavailable',
          database: 'unavailable',
        });
      }
    }
  }

  checkApiHealth();

  return () => {
    active = false;
  };
}, []);


  async function handleSaveProfile() {
    if (!fullName.trim()) {
      setSaveError('Display name cannot be empty.');
      setSaveMessage('');
      return;
    }

    setSaving(true);
    setSaveMessage('');
    setSaveError('');

    try {
      await updateProfile(fullName);
      setSaveMessage('Profile updated successfully.');
    } catch (error) {
      setSaveError(error.message || 'Could not update profile.');
    } finally {
      setSaving(false);
    }
  }

  const initial = (user?.full_name || user?.email || 'U')
    .trim()
    .charAt(0)
    .toUpperCase();

  return (
    <div className="max-w-2xl space-y-5">

      {/* Profile */}
      <SettingsSection title="Profile">
        <div className="flex items-center gap-4 mb-4">
          <div className="w-12 h-12 rounded-full bg-indigo-600 flex items-center justify-center text-white font-bold text-lg">
            {initial}
          </div>
          <div>
            <p className="font-semibold text-slate-800">
              {user?.full_name || 'No display name set'}
            </p>
            <p className="text-sm text-slate-500">
              {user?.email || ''}
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="text-xs font-medium text-slate-500 block mb-1">
              Display Name
            </label>
            <input
              type="text"
              value={fullName}
              onChange={(e) => {
                setFullName(e.target.value);
                setSaveMessage('');
                setSaveError('');
              }}
              maxLength={100}
              placeholder="Enter your display name"
              className="w-full text-sm border border-slate-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div>
            <label className="text-xs font-medium text-slate-500 block mb-1">
              Email
            </label>
            <input
              type="email"
              value={user?.email || ''}
              readOnly
              className="w-full text-sm border border-slate-200 rounded-lg px-3 py-2 bg-slate-50 text-slate-500 cursor-not-allowed"
            />
          </div>
        </div>

        <Button
          variant="outline"
          size="sm"
          className="mt-4"
          onClick={handleSaveProfile}
          disabled={saving || !fullName.trim()}
        >
          {saving ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Saving...
            </>
          ) : (
            'Save Profile'
          )}
        </Button>

        {saveMessage && (
          <p className="flex items-center gap-2 text-sm text-emerald-600 mt-3">
            <CheckCircle2 className="w-4 h-4" />
            {saveMessage}
          </p>
        )}

        {saveError && (
          <p className="flex items-center gap-2 text-sm text-red-600 mt-3">
            <AlertCircle className="w-4 h-4" />
            {saveError}
          </p>
        )}
      </SettingsSection>

      {/* Appearance */}
      <SettingsSection title="Appearance">
        <div className="flex gap-2">
          {['light', 'dark', 'system'].map((t) => (
            <button
              key={t}
              onClick={() => setTheme(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium capitalize border transition-all ${
                theme === t
                  ? 'bg-indigo-600 text-white border-indigo-600'
                  : 'bg-white text-slate-600 border-slate-200 hover:border-indigo-300'
              }`}
            >
              {t}
            </button>
          ))}
        </div>
        <p className="text-xs text-slate-400 mt-3">
          Dark mode is coming soon. Currently only light theme is supported.
        </p>
      </SettingsSection>

      {/* Notifications */}
      <SettingsSection title="Notifications">
        <div className="space-y-4">
          <ToggleSwitch
            label="New reviews on saved anime"
            enabled={notifications.reviews}
            onToggle={() =>
              setNotifications((p) => ({ ...p, reviews: !p.reviews }))
            }
          />
          <ToggleSwitch
            label="Pipeline failure alerts"
            enabled={notifications.pipeline}
            onToggle={() =>
              setNotifications((p) => ({ ...p, pipeline: !p.pipeline }))
            }
          />
          <ToggleSwitch
            label="New recommendation available"
            enabled={notifications.recommendations}
            onToggle={() =>
              setNotifications((p) => ({
                ...p,
                recommendations: !p.recommendations,
              }))
            }
          />
        </div>
      </SettingsSection>

      {/* API Status - to be connected to live health checks next */}
      
{/* API Status */}
<SettingsSection title="API Status">
  <div className="space-y-3">
    {[
      {
        label: 'Frontend (React + Vite)',
        status: 'operational',
      },
      {
        label: 'FastAPI Backend',
        status: apiStatus.backend,
      },
      {
        label: 'PostgreSQL (Neon)',
        status: apiStatus.database,
      },
      {
        label: 'Kafka',
        status: 'not configured',
      },
    ].map((s) => {
      const isHealthy = ['operational', 'connected'].includes(s.status);
      const isChecking = s.status === 'checking';

      return (
        <div
          key={s.label}
          className="flex items-center justify-between"
        >
          <span className="text-sm text-slate-600">
            {s.label}
          </span>

          <Badge
            variant={
              isHealthy
                ? 'success'
                : isChecking
                ? 'default'
                : 'default'
            }
          >
            {s.status}
          </Badge>
        </div>
      );
    })}
  </div>

  <p className="text-xs text-slate-400 mt-3">
    Live backend and database health reported by the production API.
    Kafka is not currently configured.
  </p>
</SettingsSection>


      {/* Data */}
      <SettingsSection title="Data & Refresh">
        <p className="text-sm text-slate-600 mb-3">
          Anime analytics are served through the production API and PostgreSQL
          database, with data processed by the AniVerse ETL pipeline.
        </p>
        <div className="flex items-center gap-2 text-sm text-emerald-600">
          <CheckCircle2 className="w-4 h-4" />
          <span>Production data connected</span>
        </div>
      </SettingsSection>

    </div>
  );
}
