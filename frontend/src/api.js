/**
 * Axios client for the Car Rental API.
 * The frontend talks to the backend only through these HTTP helpers.
 */
import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

/** Normalize FastAPI/Pydantic error payloads into a display string. */
export function getErrorMessage(error) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || JSON.stringify(item)).join(", ");
  }
  return error?.message || "Request failed";
}

export async function createCar(payload) {
  const { data } = await api.post("/cars/", payload);
  return data;
}

export async function fetchAvailableCars(startDate, endDate) {
  const params = {};
  if (startDate) params.start_date = startDate;
  if (endDate) params.end_date = endDate;
  const { data } = await api.get("/cars/", { params });
  return data;
}

export async function rentCar(carId, payload) {
  const { data } = await api.post(`/cars/${carId}/rent`, payload);
  return data;
}

export async function fetchRentals() {
  const { data } = await api.get("/rentals/");
  return data;
}

export async function cancelRental(rentalId) {
  await api.delete(`/rentals/${rentalId}`);
}

export async function fetchFleetStats(startDate, endDate) {
  const params = {};
  if (startDate) params.start_date = startDate;
  if (endDate) params.end_date = endDate;
  const { data } = await api.get("/stats/", { params });
  return data;
}

/** Subscribe to fleet change events used for live availability updates. */
export function subscribeToFleetEvents(onEvent) {
  const source = new EventSource("http://localhost:8000/events");
  source.onmessage = (event) => {
    try {
      onEvent(JSON.parse(event.data));
    } catch {
      onEvent({ type: "message" });
    }
  };
  return source;
}

export default api;
