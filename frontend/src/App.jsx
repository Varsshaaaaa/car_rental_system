/**
 * Car rental dashboard: available cars, booking, cancellation, and live updates.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Charts from "./Charts.jsx";
import {
  cancelRental,
  createCar,
  fetchAvailableCars,
  fetchFleetStats,
  fetchRentals,
  getErrorMessage,
  rentCar,
  subscribeToFleetEvents,
} from "./api";

/** Convert datetime-local values (YYYY-MM-DDTHH:MM) to API timestamps. */
function toApiDateTime(value) {
  if (!value) return "";
  return value.length === 16 ? `${value}:00` : value;
}

function defaultStart() {
  const date = new Date();
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

function defaultEnd() {
  const date = new Date();
  date.setDate(date.getDate() + 2);
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

function parseLocal(value) {
  return new Date(toApiDateTime(value));
}

function formatDisplay(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString([], {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function rangesOverlap(startA, endA, startB, endB) {
  return startA < endB && startB < endA;
}

function rentalDays(start, end) {
  const ms = parseLocal(end) - parseLocal(start);
  if (!(ms > 0)) return 0;
  return ms / (1000 * 60 * 60 * 24);
}

const WINDOW_ERROR = "The end time must be after the start time.";

function isValidWindow(start, end) {
  return Boolean(start && end && parseLocal(end) > parseLocal(start));
}

function explainError(message) {
  const text = (message || "").toLowerCase();
  if (text.includes("overlapping")) {
    return "That car is already booked for part of this window. Choose another car, or change the dates so they do not overlap.";
  }
  if (text.includes("all cars are rented")) {
    return "Every car is booked for these dates. Pick a different window, or cancel an existing rental first.";
  }
  if (text.includes("not found")) {
    return "That ID does not exist. Check the car list or the rental ID, then try again.";
  }
  if (text.includes("end_date must be after")) {
    return WINDOW_ERROR;
  }
  return message;
}

function CarGlyph() {
  return (
    <svg className="car-glyph" viewBox="0 0 120 48" aria-hidden="true">
      <path
        d="M18 30h84c4 0 8 3 8 7v3H10v-3c0-4 4-7 8-7Zm10-4 8-12h36l12 12H28Z"
        fill="currentColor"
      />
      <circle cx="34" cy="40" r="6" fill="#14213d" />
      <circle cx="86" cy="40" r="6" fill="#14213d" />
    </svg>
  );
}

export default function App() {
  const [startDate, setStartDate] = useState(defaultStart);
  const [endDate, setEndDate] = useState(defaultEnd);
  const [cars, setCars] = useState([]);
  const [rentals, setRentals] = useState([]);
  const [stats, setStats] = useState(null);
  const [selectedCarId, setSelectedCarId] = useState("");
  const [userName, setUserName] = useState("");
  const [cancelId, setCancelId] = useState("");
  const [carMake, setCarMake] = useState("");
  const [carModel, setCarModel] = useState("");
  const [carYear, setCarYear] = useState(String(new Date().getFullYear()));
  const [carRate, setCarRate] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [fetchError, setFetchError] = useState("");
  const [loading, setLoading] = useState(false);
  const [liveStatus, setLiveStatus] = useState("connecting");
  const [lastUpdated, setLastUpdated] = useState("");

  const selectedCar = useMemo(
    () => cars.find((car) => String(car.id) === String(selectedCarId)),
    [cars, selectedCarId]
  );

  const days = rentalDays(startDate, endDate);
  const estimatedCost = selectedCar && days > 0 ? selectedCar.daily_rate * days : null;

  const bookedForWindow = useMemo(() => {
    if (!stats?.cars) return [];
    const start = parseLocal(startDate);
    const end = parseLocal(endDate);
    return stats.cars
      .filter((car) => !car.available_for_period)
      .map((car) => {
        const booking = rentals.find(
          (rental) =>
            rental.car_id === car.id &&
            rangesOverlap(
              start,
              end,
              new Date(rental.start_date),
              new Date(rental.end_date)
            )
        );
        return { ...car, booking };
      });
  }, [stats, rentals, startDate, endDate]);

  const refresh = useCallback(async () => {
    if (!isValidWindow(startDate, endDate)) {
      setFetchError(WINDOW_ERROR);
      return;
    }
    try {
      const [availableCars, activeRentals, fleetStats] = await Promise.all([
        fetchAvailableCars(toApiDateTime(startDate), toApiDateTime(endDate)),
        fetchRentals(),
        fetchFleetStats(toApiDateTime(startDate), toApiDateTime(endDate)),
      ]);
      setCars(availableCars);
      setRentals(activeRentals);
      setStats(fleetStats);
      setLastUpdated(new Date().toLocaleTimeString());
      setFetchError("");
    } catch (err) {
      setFetchError(explainError(getErrorMessage(err)));
    }
  }, [startDate, endDate]);

  const refreshRef = useRef(refresh);
  useEffect(() => {
    refreshRef.current = refresh;
  }, [refresh]);

  useEffect(() => {
    refresh();
    // Polling is a backup if the live event stream drops.
    const timer = setInterval(refresh, 4000);
    return () => clearInterval(timer);
  }, [refresh]);

  useEffect(() => {
    const source = subscribeToFleetEvents((event) => {
      if (event.type === "connected" || event.type === "heartbeat") {
        setLiveStatus("live");
        return;
      }
      if (event.type === "fleet_changed") {
        setLiveStatus("live");
        refreshRef.current();
      }
    });
    source.onerror = () => setLiveStatus("reconnecting");
    return () => source.close();
  }, []);

  async function handleAddCar(event) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    setError("");
    const make = carMake.trim();
    const model = carModel.trim();
    const year = Number(carYear);
    const dailyRate = Number(carRate);
    if (!make || !model) {
      setError("Make and model are required.");
      setLoading(false);
      return;
    }
    if (!Number.isInteger(year) || year < 1886 || year > 2100) {
      setError("Year must be a whole number between 1886 and 2100.");
      setLoading(false);
      return;
    }
    if (!Number.isFinite(dailyRate) || dailyRate <= 0) {
      setError("Daily rate must be greater than 0.");
      setLoading(false);
      return;
    }
    try {
      const created = await createCar({
        make,
        model,
        year,
        daily_rate: dailyRate,
      });
      setMessage(
        `Car added: ${created.make} ${created.model} (${created.year}) · ID ${created.id}.`
      );
      setCarMake("");
      setCarModel("");
      setCarRate("");
      await refresh();
    } catch (err) {
      setError(explainError(getErrorMessage(err)));
    } finally {
      setLoading(false);
    }
  }

  async function handleRent(event) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    setError("");
    const carId = Number(selectedCarId);
    if (!Number.isInteger(carId) || carId < 1) {
      setError("Please enter a valid positive Car ID.");
      setLoading(false);
      return;
    }
    if (!isValidWindow(startDate, endDate)) {
      setError(WINDOW_ERROR);
      setLoading(false);
      return;
    }
    try {
      const rental = await rentCar(carId, {
        user_name: userName,
        start_date: toApiDateTime(startDate),
        end_date: toApiDateTime(endDate),
      });
      setMessage(
        `Rental created. ID ${rental.id}. Use this ID below if you need to cancel.`
      );
      setSelectedCarId("");
      await refresh();
    } catch (err) {
      setError(explainError(getErrorMessage(err)));
    } finally {
      setLoading(false);
    }
  }

  async function handleCancel(event) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    setError("");
    const rentalId = Number(cancelId);
    if (!Number.isInteger(rentalId) || rentalId < 1) {
      setError("Please enter a valid positive Rental ID.");
      setLoading(false);
      return;
    }
    try {
      await cancelRental(rentalId);
      setMessage(`Rental ${rentalId} cancelled. Those dates are available again.`);
      setCancelId("");
      await refresh();
    } catch (err) {
      setError(explainError(getErrorMessage(err)));
    } finally {
      setLoading(false);
    }
  }

  const liveCopy =
    liveStatus === "live"
      ? "Live"
      : liveStatus === "reconnecting"
        ? "Reconnecting"
        : "Connecting";

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">CR</span>
          <div>
            <p className="brand-kicker">Fleet desk</p>
            <h1>Car Rental</h1>
          </div>
        </div>
        <div className={`live-chip ${liveStatus}`}>
          <span className="dot" />
          {liveCopy}
          <small>Updated {lastUpdated || "—"}</small>
        </div>
      </header>

      <main className="page">
        <section className="booking-bar">
          <div className="booking-copy">
            <h2>Find a free car</h2>
            <p>
              Pick a window first. Only cars with no overlapping booking appear below. A
              rental that ends at 10:00 can be followed by one that starts at 10:00.
            </p>
          </div>
          <div className="booking-fields">
            <label>
              Start
              <input
                type="datetime-local"
                value={startDate}
                onChange={(event) => setStartDate(event.target.value)}
              />
            </label>
            <label>
              End
              <input
                type="datetime-local"
                value={endDate}
                onChange={(event) => setEndDate(event.target.value)}
              />
            </label>
            <button type="button" className="ghost" onClick={refresh}>
              Refresh
            </button>
          </div>
          <p className="window-note">
            {formatDisplay(startDate)} → {formatDisplay(endDate)}
            {days > 0 ? ` · ${days.toFixed(2)} day(s)` : ""}
            {" · "}
            Demo: 30 Dec 2026 10:00 to 2 Jan 2027 10:00 hides the booked Camry.
          </p>
        </section>

        {fetchError || error ? (
          <p className="banner error" role="alert">
            {fetchError || error}
          </p>
        ) : null}
        {message ? (
          <p className="banner success" role="status">
            {message}
          </p>
        ) : null}

        <div className="workspace">
          <div className="fleet-col">
            <div className="section-head">
              <div>
                <h2>Available cars</h2>
                <p className="hint">
                  Make, model, year, and daily rate for every car free in this window.
                </p>
              </div>
              <span className="count-pill">{cars.length} free</span>
            </div>

            {cars.length === 0 ? (
              <div className="empty-card">
                No cars are available for these dates. Change the window or cancel a
                rental that overlaps it.
              </div>
            ) : (
              <div className="car-grid">
                {cars.map((car) => {
                  const selected = String(car.id) === String(selectedCarId);
                  return (
                    <article
                      key={car.id}
                      className={`car-card ${selected ? "selected" : ""}`}
                    >
                      <div className="car-card-top">
                        <span>ID {car.id}</span>
                        <span>{car.year}</span>
                      </div>
                      <CarGlyph />
                      <h3>
                        {car.make} {car.model}
                      </h3>
                      <p className="car-meta">
                        {car.make} · {car.model} · {car.year}
                      </p>
                      <div className="car-card-bottom">
                        <strong>
                          ${car.daily_rate.toFixed(2)}
                          <small>/ day</small>
                        </strong>
                        <button
                          type="button"
                          className={selected ? "selected-btn" : ""}
                          onClick={() => setSelectedCarId(String(car.id))}
                        >
                          {selected ? "Selected" : "Select"}
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            )}

            {bookedForWindow.length > 0 ? (
              <div className="booked-panel">
                <h3>Unavailable for these dates</h3>
                <p className="hint">
                  These cars stay off the available list because a rental overlaps the
                  selected window.
                </p>
                <ul>
                  {bookedForWindow.map((car) => (
                    <li key={car.id}>
                      <strong>
                        {car.label} · ID {car.id}
                      </strong>
                      {car.booking ? (
                        <span>
                          Booked by {car.booking.user_name} · rental ID {car.booking.id}{" "}
                          · {formatDisplay(car.booking.start_date)} to{" "}
                          {formatDisplay(car.booking.end_date)}
                        </span>
                      ) : (
                        <span>Already booked for an overlapping period.</span>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}

            <section className="insights">
              <h2>Fleet charts</h2>
              <p className="hint">
                These charts follow the same date window as the available-car list.
              </p>
              <Charts stats={stats} />
            </section>
          </div>

          <aside className="side-col">
            <section className="panel">
              <h2>Rent a car</h2>
              <p className="hint">
                Enter the renter and confirm the period. Keep the rental ID from the
                success message if you need to cancel.
              </p>
              <form onSubmit={handleRent} className="stack">
                <label>
                  Car ID
                  <input
                    required
                    type="number"
                    min="1"
                    step="1"
                    inputMode="numeric"
                    value={selectedCarId}
                    onChange={(event) => setSelectedCarId(event.target.value)}
                  />
                </label>
                <label>
                  User name
                  <input
                    required
                    placeholder="Ada Lovelace"
                    value={userName}
                    onChange={(event) => setUserName(event.target.value)}
                  />
                </label>
                <label>
                  Start
                  <input
                    required
                    type="datetime-local"
                    value={startDate}
                    onChange={(event) => setStartDate(event.target.value)}
                  />
                </label>
                <label>
                  End
                  <input
                    required
                    type="datetime-local"
                    value={endDate}
                    onChange={(event) => setEndDate(event.target.value)}
                  />
                </label>
                {selectedCar ? (
                  <div className="quote">
                    <span>
                      {selectedCar.make} {selectedCar.model}
                    </span>
                    <strong>
                      {estimatedCost != null
                        ? `$${estimatedCost.toFixed(2)}`
                        : `$${selectedCar.daily_rate.toFixed(2)} / day`}
                    </strong>
                    <small>
                      {selectedCar.year} · ${selectedCar.daily_rate.toFixed(2)} / day
                      {days > 0 ? ` · ${days.toFixed(2)} day(s)` : ""}
                    </small>
                  </div>
                ) : (
                  <p className="hint">Select a car from the list to see a quote.</p>
                )}
                <button type="submit" disabled={loading || !selectedCarId}>
                  {loading ? "Saving..." : "Rent"}
                </button>
              </form>
            </section>

            <section className="panel">
              <h2>Cancel a rental</h2>
              <p className="hint">
                Cancellation is by rental ID. Choose Use ID, then confirm. The car
                becomes free for those dates again.
              </p>
              <form onSubmit={handleCancel} className="stack">
                <label>
                  Rental ID
                  <input
                    required
                    type="number"
                    min="1"
                    step="1"
                    inputMode="numeric"
                    value={cancelId}
                    onChange={(event) => setCancelId(event.target.value)}
                  />
                </label>
                <button type="submit" className="danger" disabled={loading}>
                  Cancel rental
                </button>
              </form>

              {rentals.length === 0 ? (
                <p className="hint">No rentals yet.</p>
              ) : (
                <ul className="rental-list">
                  {rentals.map((rental) => (
                    <li key={rental.id}>
                      <div>
                        <strong>Rental {rental.id}</strong>
                        <span>
                          Car {rental.car_id} · {rental.user_name}
                        </span>
                        <span>
                          {formatDisplay(rental.start_date)} →{" "}
                          {formatDisplay(rental.end_date)}
                        </span>
                      </div>
                      <button
                        type="button"
                        className="ghost"
                        onClick={() => setCancelId(String(rental.id))}
                      >
                        Use ID
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="panel">
              <h2>Add a car</h2>
              <p className="hint">
                Add a new vehicle to the fleet. It becomes available for booking right
                away.
              </p>
              <form onSubmit={handleAddCar} className="stack">
                <label>
                  Make
                  <input
                    required
                    placeholder="Toyota"
                    value={carMake}
                    onChange={(event) => setCarMake(event.target.value)}
                  />
                </label>
                <label>
                  Model
                  <input
                    required
                    placeholder="Corolla"
                    value={carModel}
                    onChange={(event) => setCarModel(event.target.value)}
                  />
                </label>
                <label>
                  Year
                  <input
                    required
                    type="number"
                    min="1886"
                    max="2100"
                    step="1"
                    value={carYear}
                    onChange={(event) => setCarYear(event.target.value)}
                  />
                </label>
                <label>
                  Daily rate ($)
                  <input
                    required
                    type="number"
                    min="0.01"
                    step="0.01"
                    placeholder="50.00"
                    value={carRate}
                    onChange={(event) => setCarRate(event.target.value)}
                  />
                </label>
                <button type="submit" disabled={loading}>
                  {loading ? "Saving..." : "Add car"}
                </button>
              </form>
            </section>
          </aside>
        </div>
      </main>
    </div>
  );
}
