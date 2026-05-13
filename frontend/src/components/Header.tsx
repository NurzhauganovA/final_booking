import { useRoomContext } from '../context/RoomContext';
import { useAuth } from '../context/AuthContext';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { LogoWhite, LogoDark } from '../assets';

export default function Header() {
  const { resetRoomFilterData } = useRoomContext();
  const { user, logout, loading } = useAuth();
  const [header, setHeader] = useState(false);

  useEffect(() => {
    const handler = () => setHeader(window.scrollY > 50);
    window.addEventListener('scroll', handler);
    return () => window.removeEventListener('scroll', handler);
  }, []);

  const navClass = `${header ? 'text-primary' : 'text-white'}
        flex flex-wrap justify-center gap-x-4 lg:gap-x-8 font-tertiary tracking-[3px] text-[15px] items-center uppercase`;

  return (
    <header
      className={`fixed z-50 w-full min-h-[72px] py-6 transition-colors duration-300 
      ${header ? 'bg-white shadow-lg' : 'bg-transparent'}`}
    >
      <div className="container mx-auto max-w-7xl flex flex-col lg:flex-row items-center lg:justify-between gap-y-6 lg:gap-y-0 h-full">
        <Link to="/" onClick={resetRoomFilterData} className="block w-[160px] shrink-0" aria-label="Home">
          {header ? (
            <LogoDark className="w-[160px] h-auto block" />
          ) : (
            <LogoWhite className="w-[160px] h-auto block" />
          )}
        </Link>
        <nav className={navClass}>
          <Link to="/" className="transition hover:text-accent" onClick={resetRoomFilterData}>
            Home
          </Link>
          <Link to="/#rooms" className="transition hover:text-accent" onClick={resetRoomFilterData}>
            Rooms
          </Link>
          <Link to="/restaurant" className="transition hover:text-accent">
            Restaurant
          </Link>
          <Link to="/spa" className="transition hover:text-accent">
            Spa
          </Link>
          <Link to="/my-bookings" className="transition hover:text-accent">
            My bookings
          </Link>
          {!loading && user ? (
            <>
              <span className={`hidden md:inline max-w-[140px] truncate ${header ? 'text-grey-500' : 'text-white/80'}`}>
                {user.email}
              </span>
              <button
                type="button"
                className="transition hover:text-accent bg-transparent border-0 cursor-pointer uppercase font-tertiary tracking-[3px]"
                onClick={logout}
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="transition hover:text-accent">
                Sign in
              </Link>
              <Link to="/register" className="transition hover:text-accent">
                Register
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
