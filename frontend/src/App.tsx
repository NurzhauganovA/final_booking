import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { Footer, Header, PageNotFound } from './components';
import {
  BookRoom,
  Home,
  Login,
  MyBookings,
  PayBooking,
  PayServiceBooking,
  Register,
  Restaurant,
  RoomDetails,
  Spa,
} from './pages';

function App() {
  return (
    <main className="">
      <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
        <Header />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/room/:id" element={<RoomDetails />} />
          <Route path="/restaurant" element={<Restaurant />} />
          <Route path="/spa" element={<Spa />} />
          <Route path="/book/:roomTypeId" element={<BookRoom />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/pay/:bookingId" element={<PayBooking />} />
          <Route path="/pay/restaurant/:bookingId" element={<PayServiceBooking />} />
          <Route path="/pay/spa/:bookingId" element={<PayServiceBooking />} />
          <Route path="/my-bookings" element={<MyBookings />} />
          <Route path="*" element={<PageNotFound />} />
        </Routes>
        <Footer />
      </BrowserRouter>
    </main>
  );
}

export default App;
