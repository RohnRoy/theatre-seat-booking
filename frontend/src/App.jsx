
import { useEffect, useState } from 'react'
import {
  BrowserRouter,
  Link,
  Navigate,
  Route,
  Routes,
  useNavigate,
  useParams,
} from 'react-router-dom'
import { getTheatres } from './api/theatres'
import { getShows, getShow } from './api/shows'
import {
  createBooking,
  getBookingsByPhone,
  cancelBooking,
} from './api/bookings'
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
          <Route path="/booking-details" element={<BookingDetailsPage />} />
          <Route path="/my-bookings" element={<MyBookingsPage />} />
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
  const navigate = useNavigate()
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

  function continueToBooking() {
    sessionStorage.setItem(
      'pendingBooking',
      JSON.stringify({
        show_id: show.id,
        seat_ids: selectedSeats,
      })
    )

    navigate('/booking-details')
  }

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
                onClick={continueToBooking}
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

function BookingDetailsPage() {
  const navigate = useNavigate()
  const [pendingBooking, setPendingBooking] = useState(null)
  const [show, setShow] = useState(null)
  const [customerName, setCustomerName] = useState('')
  const [phoneNumber, setPhoneNumber] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [booking, setBooking] = useState(null)

  useEffect(() => {
    let active = true

    async function loadBookingDetails() {
      try {
        const storedBooking = sessionStorage.getItem('pendingBooking')

        if (!storedBooking) {
          navigate('/theatres', { replace: true })
          return
        }

        const parsedBooking = JSON.parse(storedBooking)

        if (
          !parsedBooking.show_id ||
          !Array.isArray(parsedBooking.seat_ids) ||
          parsedBooking.seat_ids.length === 0
        ) {
          sessionStorage.removeItem('pendingBooking')
          navigate('/theatres', { replace: true })
          return
        }

        const showData = await getShow(parsedBooking.show_id)

        if (active) {
          setPendingBooking(parsedBooking)
          setShow(showData)
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Unable to load booking details.')
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    loadBookingDetails()

    return () => {
      active = false
    }
  }, [navigate])

  function formatShowDate(dateString) {
    return new Date(dateString).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    })
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    if (!customerName.trim() || !phoneNumber.trim()) {
      setError('Please enter your name and phone number.')
      return
    }

    setSubmitting(true)

    try {
      const result = await createBooking({
        show_id: pendingBooking.show_id,
        seat_ids: pendingBooking.seat_ids,
        customer_name: customerName.trim(),
        phone_number: phoneNumber.trim(),
      })

      setBooking(result)
      sessionStorage.removeItem('pendingBooking')
    } catch (err) {
      setError(err.message || 'Unable to complete your booking.')
    } finally {
      setSubmitting(false)
    }
  }

  const selectedSeats = show && pendingBooking
    ? show.seats.filter((seat) =>
        pendingBooking.seat_ids.includes(seat.seat_id)
      )
    : []

  if (loading) {
    return <p className="message">Loading booking details...</p>
  }

  if (booking) {
    return (
      <section className="booking-result">
        <div className="page-heading">
          <h1>Booking confirmed</h1>
          <p>Your seats have been booked successfully.</p>
        </div>

        <div className="booking-confirmation">
          <p className="confirmation-label">Booking code</p>
          <h2>{booking.booking_code}</h2>
          <p>Movie: {show.movie_title}</p>
          <p>Theatre: {show.theatre.name}</p>
          <p>Seats: {selectedSeats.map(
            (seat) => `${seat.row_label}${seat.seat_number}`
          ).join(', ')}</p>
          <p>Name: {customerName}</p>
          <p>Phone: {phoneNumber}</p>

          <button
            type="button"
            className="primary-button"
            onClick={() => navigate('/theatres')}
          >
            Back to theatres
          </button>
        </div>
      </section>
    )
  }

  if (!show || !pendingBooking) {
    return (
      <section>
        <p className="message error-message">
          {error || 'Booking details could not be loaded.'}
        </p>
        <Link to="/theatres" className="back-link">
          Back to theatres
        </Link>
      </section>
    )
  }

  return (
    <section>
      <Link
        to={`/shows/${show.id}/seats`}
        className="back-link"
      >
        ← Back to seat selection
      </Link>

      <div className="page-heading">
        <h1>Complete your booking</h1>
        <p>Review your seats and enter your contact details.</p>
      </div>

      <div className="booking-form-layout">
        <div className="booking-review">
          <h2>Booking summary</h2>
          <p><strong>Movie:</strong> {show.movie_title}</p>
          <p><strong>Theatre:</strong> {show.theatre.name}</p>
          <p><strong>Location:</strong> {show.theatre.location}</p>
          <p><strong>Date:</strong> {formatShowDate(show.starts_at)}</p>
          <p>
            <strong>Seats:</strong>{' '}
            {selectedSeats.map(
              (seat) => `${seat.row_label}${seat.seat_number}`
            ).join(', ')}
          </p>
          <p><strong>Total seats:</strong> {selectedSeats.length}</p>
        </div>

        <form className="booking-form" onSubmit={handleSubmit}>
          <h2>Customer details</h2>

          <label htmlFor="customer-name">Full name</label>
          <input
            id="customer-name"
            type="text"
            value={customerName}
            onChange={(event) => setCustomerName(event.target.value)}
            maxLength={150}
            required
            placeholder="Enter your full name"
          />

          <label htmlFor="phone-number">Phone number</label>
          <input
            id="phone-number"
            type="tel"
            value={phoneNumber}
            onChange={(event) => setPhoneNumber(event.target.value)}
            maxLength={20}
            required
            placeholder="Enter your phone number"
          />

          {error && (
            <p className="message error-message">{error}</p>
          )}

          <button
            type="submit"
            className="primary-button"
            disabled={submitting}
          >
            {submitting ? 'Confirming booking...' : 'Confirm booking'}
          </button>
        </form>
      </div>
    </section>
  )
}

function MyBookingsPage() {
  const [phoneNumber, setPhoneNumber] = useState('')
  const [searchedPhone, setSearchedPhone] = useState('')
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  const [error, setError] = useState('')
  const [confirmCancelCode, setConfirmCancelCode] = useState('')
  const [cancelingCode, setCancelingCode] = useState('')

  function formatShowDate(dateString) {
    if (!dateString) return 'Date unavailable'

    const date = new Date(dateString)

    if (Number.isNaN(date.getTime())) {
      return 'Date unavailable'
    }

    return date.toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    })
  }

  async function handleSearch(event) {
    event.preventDefault()

    const phone = phoneNumber.trim()

    if (!phone) {
      setError('Please enter your phone number.')
      return
    }

    setLoading(true)
    setError('')
    setBookings([])
    setSearchedPhone(phone)
    setSearched(true)
    setConfirmCancelCode('')

    try {
      const data = await getBookingsByPhone(phone)
      setBookings(data)
    } catch (err) {
      setError(err.message || 'Unable to retrieve bookings.')
    } finally {
      setLoading(false)
    }
  }

  async function handleCancel(bookingCode) {
    setCancelingCode(bookingCode)
    setError('')

    try {
      await cancelBooking(bookingCode, searchedPhone)

      const updatedBookings = await getBookingsByPhone(searchedPhone)
      setBookings(updatedBookings)
      setConfirmCancelCode('')
    } catch (err) {
      setError(err.message || 'Unable to cancel this booking.')
    } finally {
      setCancelingCode('')
    }
  }

  function getBookingDetails(booking) {
    const show = booking.show || {}

    return {
      movieTitle: show.movie_title || booking.movie_title || 'Movie',
      startsAt:
        show.starts_at ||
        booking.starts_at ||
        booking.show_starts_at,
      theatreName: show.theatre_name || booking.theatre_name || '',
      theatreLocation:
        show.theatre_location ||
        booking.theatre_location ||
        '',
      seats: booking.seats || [],
    }
  }

  return (
    <section>
      <div className="page-heading">
        <h1>My Bookings</h1>
        <p>Enter the phone number used when making your booking.</p>
      </div>

      <form className="booking-search-form" onSubmit={handleSearch}>
        <label htmlFor="booking-phone">Phone number</label>

        <div className="booking-search-controls">
          <input
            id="booking-phone"
            type="tel"
            value={phoneNumber}
            onChange={(event) => setPhoneNumber(event.target.value)}
            maxLength={20}
            required
            placeholder="Enter your phone number"
          />

          <button
            type="submit"
            className="primary-button"
            disabled={loading}
          >
            {loading ? 'Searching...' : 'Find bookings'}
          </button>
        </div>
      </form>

      {error && (
        <p className="message error-message">{error}</p>
      )}

      {loading && (
        <p className="message">Loading bookings...</p>
      )}

      {!loading && searched && !error && bookings.length === 0 && (
        <p className="message">
          No bookings found for this phone number.
        </p>
      )}

      {!loading && bookings.length > 0 && (
        <div className="my-bookings-list">
          {bookings.map((booking) => {
            const details = getBookingDetails(booking)
            const isConfirmed = booking.status === 'CONFIRMED'

            return (
              <article
                className="my-booking-card"
                key={booking.booking_code}
              >
                <div className="my-booking-header">
                  <h2>{details.movieTitle}</h2>

                  <span
                    className={`booking-status ${
                      isConfirmed ? 'status-confirmed' : 'status-cancelled'
                    }`}
                  >
                    {booking.status}
                  </span>
                </div>

                <p>
                  <strong>Theatre:</strong> {details.theatreName}
                </p>

                {details.theatreLocation && (
                  <p>
                    <strong>Location:</strong> {details.theatreLocation}
                  </p>
                )}

                <p>
                  <strong>Show:</strong> {formatShowDate(details.startsAt)}
                </p>

                <p>
                  <strong>Seats:</strong>{' '}
                  {details.seats.map((seat) =>
                    `${seat.row_label}${seat.seat_number}`
                  ).join(', ')}
                </p>

                <p className="booking-code">
                  <strong>Booking code:</strong> {booking.booking_code}
                </p>

                {isConfirmed && (
                  <div className="cancel-booking-actions">
                    {confirmCancelCode === booking.booking_code ? (
                      <div className="cancel-confirmation">
                        <p>Are you sure you want to cancel this booking?</p>

                        <button
                          type="button"
                          className="cancel-button"
                          disabled={cancelingCode === booking.booking_code}
                          onClick={() => handleCancel(booking.booking_code)}
                        >
                          {cancelingCode === booking.booking_code
                            ? 'Cancelling...'
                            : 'Yes, cancel booking'}
                        </button>

                        <button
                          type="button"
                          className="secondary-button"
                          disabled={cancelingCode === booking.booking_code}
                          onClick={() => setConfirmCancelCode('')}
                        >
                          Keep booking
                        </button>
                      </div>
                    ) : (
                      <button
                        type="button"
                        className="cancel-button"
                        onClick={() =>
                          setConfirmCancelCode(booking.booking_code)
                        }
                      >
                        Cancel booking
                      </button>
                    )}
                  </div>
                )}
              </article>
            )
          })}
        </div>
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
