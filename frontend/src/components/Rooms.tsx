import { useRoomContext } from '../context/RoomContext';
import { SpinnerDotted } from 'spinners-react';
import Room from './Room';

/**
 * Room grid with loading overlay. Lists stays returned by the FastAPI catalog.
 */
export default function Rooms() {
  const { rooms, loading, loadError } = useRoomContext();

  return (
    <section className="py-24" id="rooms">
      {loading && (
        <div className="h-screen w-full fixed bottom-0 top-0 bg-black/80 z-50 grid place-items-center">
          <SpinnerDotted />
        </div>
      )}
      <div className="container mx-auto max-w-7xl lg:px-0">
        <div className="text-center">
          <p className="font-tertiary uppercase text-[15px] tracking-[6px]">Live catalog</p>
          <h2 className="font-primary text-[45px] mb-6">Rooms &amp; suites</h2>
          {loadError && (
            <div className="mx-auto max-w-xl rounded-md bg-red-50 text-red-800 px-4 py-3 text-sm mb-8">
              <p className="font-semibold mb-1">Could not load stays from the API</p>
              <p className="text-left break-words">{loadError}</p>
              <p className="text-left mt-2 text-xs text-red-700">
                Start the backend (`docker compose up` or `uvicorn`) and ensure Vite proxies `/api` to it
                (see <code className="font-mono">vite.config.ts</code>).
              </p>
            </div>
          )}
        </div>
        {!loadError && rooms.length === 0 && !loading && (
          <p className="text-center text-grey-500">No rooms match your guest count. Try lowering adults/kids.</p>
        )}
        <div className="grid grid-cols-1 max-w-sm mx-auto gap-[30px] lg:grid-cols-3 lg:max-w-none lg:mx-0 lg:items-stretch">
          {rooms.map((room) => (
            <Room key={room.id} room={room} />
          ))}
        </div>
      </div>
    </section>
  );
}
