import { BookForm, HeroSlider, Rooms, ScrollToTop } from '../components';

/**
 * Home: hero, then a full-width booking bar (always visible — no overlap under header),
 * then room grid.
 */
export default function Home() {
  return (
    <div>
      <ScrollToTop />
      <HeroSlider />
      <section className="relative z-40 border-b border-grey-200 bg-white shadow-md">
        <div className="container mx-auto max-w-7xl px-4 py-4 lg:py-5">
          <BookForm />
        </div>
      </section>
      <Rooms />
    </div>
  );
}
