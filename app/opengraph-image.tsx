import { ImageResponse } from 'next/og';

export const runtime = 'edge';
export const alt = 'A sealed official letter from the Republic of Nonsense';
export const size = { width: 1200, height: 630 };
export const contentType = 'image/png';

export default function OpenGraphImage() {
  return new ImageResponse(
    <div
      style={{
        width: '100%',
        height: '100%',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        overflow: 'hidden',
        background: 'radial-gradient(ellipse at 50% 42%, #283126 0%, #121712 56%, #090c09 100%)',
        color: '#eee8d8',
        fontFamily: 'monospace',
      }}
    >
      <div style={{ position: 'absolute', inset: 28, border: '1px solid #65664e', display: 'flex' }} />
      <div style={{ position: 'absolute', top: 67, left: 78, right: 78, display: 'flex', justifyContent: 'space-between', fontSize: 18, letterSpacing: 4, color: '#c1b995' }}>
        <span>REPUBLIC OF NONSENSE</span><span>OFFICIAL CORRESPONDENCE</span>
      </div>
      <div style={{ width: 650, height: 335, position: 'relative', marginTop: 35, background: 'linear-gradient(145deg, #eee8d9, #d6cbb5)', border: '2px solid #b9ab8f', boxShadow: '0 25px 70px rgba(0,0,0,.38)', display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
        <svg width="650" height="335" viewBox="0 0 650 335" style={{ position: 'absolute', inset: 0 }}>
          <path d="M2 2 L325 218 L648 2" fill="none" stroke="#b6a98f" strokeWidth="3" />
          <path d="M2 333 L235 150 M648 333 L415 150" fill="none" stroke="#c0b39a" strokeWidth="3" />
          <path d="M2 333 L265 185 M648 333 L385 185" fill="none" stroke="#c0b39a" strokeWidth="2" opacity=".7" />
        </svg>
        <div style={{ position: 'absolute', top: 28, right: 30, width: 82, height: 82, border: '2px solid #c4692c', borderRadius: 50, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#b75e27', fontSize: 12, textAlign: 'center', lineHeight: 1.4, transform: 'rotate(8deg)' }}>ROYAL<br />POST</div>
        <div style={{ position: 'absolute', bottom: 46, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', color: '#3b3b30' }}>
          <span style={{ fontSize: 13, letterSpacing: 5 }}>A MATTER FOR THE RECORD</span>
          <span style={{ marginTop: 13, fontSize: 29, letterSpacing: 3 }}>SEALED WITH ABSOLUTELY NO AUTHORITY</span>
        </div>
      </div>
      <div style={{ position: 'absolute', bottom: 54, display: 'flex', color: '#c4bd9e', fontSize: 15, letterSpacing: 3 }}>TAP TO OPEN · FOR ENTERTAINMENT PURPOSES ONLY</div>
    </div>,
    { ...size },
  );
}
