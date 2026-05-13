import { AdultsDropdown, CheckIn, CheckOut, KidsDropdown } from './index';
import { useRoomContext } from '../context/RoomContext';

function startOfToday(): Date {
  const t = new Date();
  t.setHours(0, 0, 0, 0);
  return t;
}

/**
 * Booking strip: dates, guests, Check Now (search). Layout keeps the submit control visible on all breakpoints.
 */
export default function BookForm() {
  const { handleCheck } = useRoomContext();

  return (
    <form className="w-full" onSubmit={handleCheck}>
      <div className="flex flex-col gap-3 lg:flex-row lg:items-stretch lg:gap-0 lg:min-h-[56px]">
        <div className="flex-1 min-w-0 min-h-[52px] border border-grey-200 lg:border-r-0 lg:border-y lg:border-l-0 lg:rounded-none flex items-center px-1">
          <CheckIn minDate={startOfToday()} />
        </div>
        <div className="flex-1 min-w-0 min-h-[52px] border border-grey-200 lg:border-r-0 lg:border-y flex items-center px-1">
          <CheckOut />
        </div>
        <div className="flex-1 min-w-0 min-h-[52px] border border-grey-200 lg:border-r-0 lg:border-y flex items-center px-1">
          <AdultsDropdown />
        </div>
        <div className="flex-1 min-w-0 min-h-[52px] border border-grey-200 lg:border-y lg:border-r flex items-center px-1">
          <KidsDropdown />
        </div>
        <button
          type="submit"
          className="btn btn-primary w-full lg:w-auto lg:min-w-[160px] shrink-0 self-stretch lg:px-6"
        >
          Check Now
        </button>
      </div>
    </form>
  );
}
