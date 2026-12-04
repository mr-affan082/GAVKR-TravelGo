import './App.css';

export default function App() {
  return (
    <div className="page-shell">
      <header className="site-header">
        <a className="brand" href="#" aria-label="TravelGo home">
          <span className="brand-mark" aria-hidden="true">T</span>
          <span>travel<span className="brand-accent">go</span></span>
        </a>
        <nav aria-label="Main navigation">
          <a href="#routes">Popular routes</a>
          <a href="#about">About</a>
        </nav>
        <a className="header-link" href="#routes">Explore Tamil Nadu <span aria-hidden="true">↗</span></a>
      </header>

      <main>
        <section className="hero">
          <div className="hero-content">
            <p className="eyebrow"><span aria-hidden="true">✦</span> YOUR JOURNEY STARTS HERE</p>
            <h1>Discover more.<br /><span>Travel further.</span></h1>
            <p className="hero-copy">
              Find inspiration for your next trip across Tamil Nadu. Explore popular
              routes and start planning your journey.
            </p>
            <a className="primary-button" href="#routes">Explore popular routes <span aria-hidden="true">↓</span></a>
            <div className="hero-note"><span className="status-dot" /> A little inspiration for the road ahead</div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="sun" />
            <div className="hill hill-back" />
            <div className="hill hill-front" />
            <div className="road" />
            <div className="route-pin pin-one">✦</div>
            <div className="route-pin pin-two">●</div>
            <div className="trip-card">
              <span className="trip-card-icon">↗</span>
              <span><strong>Somewhere new</strong><small>Just around the corner</small></span>
            </div>
          </div>
          <div className="hero-bottom">
            <span>MADE FOR THE CURIOUS</span>
            <span>CHENNAI&nbsp; · &nbsp;MADURAI&nbsp; · &nbsp;COIMBATORE</span>
          </div>
        </section>

        <section className="routes-section" id="routes">
          <div className="section-heading">
            <div>
              <p className="eyebrow">A FEW PLACES TO BEGIN</p>
              <h2>Popular journeys</h2>
            </div>
            <p>Pick a direction. The rest is up to you.</p>
          </div>
          <div className="route-grid">
            <article className="route-card route-chennai">
              <div className="route-icon" aria-hidden="true">↗</div>
              <p className="route-label">COASTAL CITY</p>
              <h3>Chennai <span>→</span> Pondicherry</h3>
              <p className="route-description">Sea breeze, cafés, and a slower pace.</p>
              <span className="route-tag">A weekend favourite</span>
            </article>
            <article className="route-card route-madurai">
              <div className="route-icon" aria-hidden="true">✳</div>
              <p className="route-label">CULTURE & HERITAGE</p>
              <h3>Chennai <span>→</span> Madurai</h3>
              <p className="route-description">Discover colourful streets and timeless history.</p>
              <span className="route-tag">Rich in stories</span>
            </article>
            <article className="route-card route-hills">
              <div className="route-icon" aria-hidden="true">⌁</div>
              <p className="route-label">HILL COUNTRY</p>
              <h3>Coimbatore <span>→</span> Ooty</h3>
              <p className="route-description">Trade the city rush for mountain air.</p>
              <span className="route-tag">Take the scenic way</span>
            </article>
          </div>
          <p className="static-notice">
            This is a static GitHub Pages preview. Live schedules, search, accounts, and bookings are not connected.
          </p>
        </section>

        <section className="about-section" id="about">
          <span className="about-star" aria-hidden="true">✳</span>
          <div>
            <p className="eyebrow">THE JOURNEY IS YOURS</p>
            <h2>Make room for the unexpected.</h2>
          </div>
          <p>TravelGo is a travel-planning project for exploring routes across Tamil Nadu. Find a new destination and make your next trip count.</p>
        </section>
      </main>

      <footer className="site-footer">
        <a className="brand" href="#"><span className="brand-mark" aria-hidden="true">T</span><span>travel<span className="brand-accent">go</span></span></a>
        <span>Explore more. Worry less.</span>
        <a href="#top" onClick={(event) => { event.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>Back to top ↑</a>
      </footer>
    </div>
  );
}
