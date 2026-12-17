import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <div className="flex h-screen flex-col items-center justify-center text-center bg-gray-50">
      <div className="text-6xl font-bold text-blue-600">404</div>
      <h1 className="text-2xl font-semibold text-slate-900 mt-2">Page Not Found</h1>
      <p className="text-slate-600 mt-2">The page you are looking for does not exist.</p>
      <Link to="/" className="mt-4 inline-block px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
        Go to Dashboard
      </Link>
    </div>
  );
}