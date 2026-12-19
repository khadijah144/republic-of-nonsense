export default function LoadingMark({ overlay = false }: { overlay?: boolean }) {
  return (
    <div className={overlay ? 'loading-overlay' : 'route-loading paper-grain'} role="status" aria-live="polite">
      <div className="loading-emblem">
        <svg className="loading-ring" viewBox="0 0 100 100" aria-hidden="true">
          <circle className="loading-track" cx="50" cy="50" r="43" />
          <circle className="loading-progress" cx="50" cy="50" r="43" />
        </svg>
        <img src="/brand/logo.svg" alt="" />
      </div>
      <span className="loading-caption">CONSULTING THE REGISTRY</span>
    </div>
  );
}
