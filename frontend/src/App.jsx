
import { useEffect, useState } from 'react'
import {
  BrowserRouter,
  Link,
  Navigate,
  Route,
  Routes,
  useParams,
} from 'react-router-dom'
import { getTheatres } from './api/theatres'
import { getShows, getShow } from './api/shows'
import './App.css'

function AppLayout() {
  return (
    <div className="app">
      <header className="header">
        <div className="container header-content">
          <Link to="/theatres" className="brand">
            Theatre Booking
          </Link>

          <nav>
            <Link to="/theatres">Theatres</Link>
            <Link to="/my-bookings">My Bookings</Link>
          </nav>
        </div>
      </header>

      <main className="container main-content">
        <Routes>
          <Route path="/" element={<Navigate to="/theatres" replace />} />
          <Route path="/theatres" element={<TheatresPage />} />
          <Route path="/theatres/:theatreId/shows" element={<ShowsPage />} />
          <Route path="/shows/:showId/seats" element={<SeatSelectionPage />} />
          <Route path="*" element={<p>Page not found.</p>} />
        </Routes>
      </main>

      <footer className="footer">
        <div className="container">
          Theatre Booking
        </div>
      </footer>
    </div>
  )
}

function TheatresPage() {
  const [theatres, setTheatres] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    async function fetchTheatres() {
      try {
        const data = await getTheatres()

        if (active) {
          setTheatres(data)
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Unable to load theatres.')
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    fetchTheatres()

    return () => {
      active = false
    }
  }, [])

  return (
    <section>
      <div className="page-heading">
        <h1>Available Theatres</h1>
        <p>Select a theatre to explore its upcoming shows.</p>
      </div>

      {loading && <p className="message">Loading theatres...</p>}

      {!loading && error && (
        <p className="message error-message">{error}</p>
      )}

      {!loading && !error && theatres.length === 0 && (
        <p className="message">No theatres are currently available.</p>
      )}

      {!loading && !error && theatres.length > 0 && (
        <div className="theatre-list">
          {theatres.map((theatre) => (
            <Link
              to={`/theatres/${theatre.id}/shows`}
              className="theatre-card"
              key={theatre.id}
            >
              <h2>{theatre.name}</h2>
              <p className="theatre-location">{theatre.location}</p>
              <p className="seat-count">{theatre.seat_count} seats</p>
              <span className="card-link">View shows →</span>
            </Link>
          ))}
        </div>
      )}
    </section>
  )
}

function ShowsPage() {
  const { theatreId } = useParams()
  const [shows, setShows] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    async function fetchShows() {
      setLoading(true)
      setError('')

      try {
        const data = await getShows(theatreId)

        if (active) {
          const upcomingShows = data.filter(
            (show) => new Date(show.starts_at) > new Date()
          )

          setShows(upcomingShows)
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Unable to load shows.')
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    fetchShows()

    return () => {
      active = false
    }
  }, [theatreId])

  function formatShowDate(dateString) {
    return new Date(dateString).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    })
  }

  return (
    <section>
      <Link to="/theatres" className="back-link">
        ← Back to theatres
      </Link>

      <div className="page-heading">
        <h1>Available Shows</h1>
        <p>Select a show to continue with seat selection.</p>
      </div>

      {loading && <p className="message">Loading shows...</p>}

      {!loading && error && (
        <p className="message error-message">{error}</p>
      )}

      {!loading && !error && shows.length === 0 && (
        <p className="message">No upcoming shows are available at this theatre.</p>
      )}

      {!loading && !error && shows.length > 0 && (
        <div className="show-list">
          {shows.map((show) => (
            <Link
              to={`/shows/${show.id}/seats`}
              className="show-card show-card-link"
              key={show.id}
            >
              <div>
                <h2>{show.movie_title}</h2>
                <p className="show-date">
                  {formatShowDate(show.starts_at)}
                </p>
                <p className="seat-count">
                  {show.available_seats} of {show.total_seats} seats available
                </p>
              </div>
              <span className="card-link">Select seats →</span>
            </Link>
          ))}
        </div>
      )}
    </section>
  )
}

function SeatSelectionPage() {
  const { showId } = useParams()
  const [show, setShow] = useState(null)
  const [selectedSeats, setSelectedSeats] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    async function fetchShow() {
      try {
        const data = await getShow(showId)

        if (active) {
          setShow(data)
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Unable to load show details.')
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    fetchShow()

    return () => {
      active = false
    }
  }, [showId])

  function toggleSeat(seatId) {
    setSelectedSeats((current) =>
      current.includes(seatId)
        ? current.filter((id) => id !== seatId)
        : [...current, seatId]
    )
  }

  function formatShowDate(dateString) {
    return new Date(dateString).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    })
  }

  const rows = show
    ? Object.groupBy(show.seats, (seat) => seat.row_label)
    : {}

  return (
    <section>
      <Link
        to={`/theatres/${show?.theatre?.id || ''}/shows`}
        className="back-link"
      >
        ← Back to shows
      </Link>

      {loading && <p className="message">Loading seats...</p>}

      {!loading && error && (
        <p className="message error-message">{error}</p>
      )}

      {!loading && !error && show && (
        <>
          <div className="page-heading">
            <h1>{show.movie_title}</h1>
            <p>{show.theatre.name} · {show.theatre.location}</p>
            <p>{formatShowDate(show.starts_at)}</p>
          </div>

          <div className="seat-selection">
            <div className="screen-label">SCREEN</div>

            <div className="seat-legend">
              <span><i className="seat-dot available-dot" /> Available</span>
              <span><i className="seat-dot selected-dot" /> Selected</span>
              <span><i className="seat-dot booked-dot" /> Booked</span>
              <span><i className="seat-dot held-dot" /> Held</span>
            </div>

            <div className="seat-grid">
              {Object.entries(rows).map(([rowLabel, seats]) => (
                <div className="seat-row" key={rowLabel}>
                  <span className="row-label">{rowLabel}</span>

                  {seats.map((seat) => {
                    const isSelected = selectedSeats.includes(seat.seat_id)
                    const isAvailable = seat.status === 'AVAILABLE'

                    return (
                      <button
                        type="button"
                        key={seat.seat_id}
                        className={[
                          'seat-button',
                          isSelected ? 'seat-selected' : '',
                          !isAvailable ? `seat-${seat.status.toLowerCase()}` : '',
                        ].filter(Boolean).join(' ')}
                        disabled={!isAvailable}
                        onClick={() => toggleSeat(seat.seat_id)}
                        aria-label={`Row ${seat.row_label}, seat ${seat.seat_number}, ${seat.status.toLowerCase()}`}
                      >
                        {seat.seat_number}
                      </button>
                    )
                  })}
                </div>
              ))}
            </div>

            <div className="selection-summary">
              <p>
                {selectedSeats.length} seat{selectedSeats.length === 1 ? '' : 's'} selected
              </p>
              <p>
                {selectedSeats.length
                  ? `Seat IDs: ${selectedSeats.join(', ')}`
                  : 'Select available seats to continue.'}
              </p>

              <button
                type="button"
                className="primary-button"
                disabled={selectedSeats.length === 0}
                onClick={() => {
                  sessionStorage.setItem(
                    'pendingBooking',
                    JSON.stringify({
                      show_id: show.id,
                      seat_ids: selectedSeats,
                    })
                  )
                  window.location.href = `/booking-details`
                }}
              >
                Continue
              </button>
            </div>
          </div>
        </>
      )}
    </section>
  )
}

function App() {
  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  )
}

export default App
