import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { SecurityScanner } from '../components/SecurityScanner';
import DetailModal from '../components/DetailModal';
import { motion } from 'framer-motion';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { Award, Image as ImageIcon, Calendar, CheckCircle2, ShieldAlert, Home, LayoutGrid, AlertTriangle } from 'lucide-react';

const Security: React.FC = () => {
  const { activitiesList } = usePortfolioStore();

  const stats = useMemo(() => {
    const totalActivities = activitiesList.length;
    const totalImages = activitiesList.reduce((acc, curr) => acc + (curr.images ? curr.images.length : 0), 0);
    const years = activitiesList.map(a => a.year).filter(Boolean);
    const minYear = years.length ? Math.min(...years) : 2556;
    const maxYear = years.length ? Math.max(...years) : 2569;

    return { totalActivities, totalImages, minYear, maxYear };
  }, [activitiesList]);

  return (
    <div className="min-h-screen bg-slate-950 font-['Prompt',_sans-serif]">
      {/* Top Navigation Bar */}
      <nav className="sticky top-0 z-40 bg-slate-950/90 backdrop-blur-xl border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <Link to="/" className="flex items-center gap-2 group">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-red-600 to-cyan-600 flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform">
                <Home size={18} className="text-white" />
              </div>
              <span className="hidden sm:block font-bold text-white text-sm">หน้าแรก</span>
            </Link>

            <div className="flex items-center gap-2">
              <Link
                to="/gallery"
                className="flex items-center gap-2 px-4 py-2 rounded-xl font-bold text-sm text-slate-400 hover:text-white hover:bg-slate-900 transition-all"
              >
                <LayoutGrid size={16} />
                <span className="hidden sm:inline">🖼️ Gallery</span>
                <span className="sm:hidden">🖼️ Gallery</span>
              </Link>
              <Link
                to="/security"
                className="flex items-center gap-2 px-4 py-2 rounded-xl font-bold text-sm bg-gradient-to-r from-cyan-500 to-red-600 text-white shadow-lg shadow-cyan-900/40"
              >
                <ShieldAlert size={16} />
                <span className="hidden sm:inline">🚨 AI Security AI</span>
                <span className="sm:hidden">🚨 Security</span>
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <header className="relative min-h-[35vh] flex flex-col justify-center items-center overflow-hidden bg-slate-950 py-12">
        <div className="absolute inset-0 opacity-30 pointer-events-none">
          <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-cyan-500 rounded-full blur-[140px]" />
          <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-red-600 rounded-full blur-[140px]" />
        </div>

        <div className="relative z-10 text-center px-4 max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <span className="inline-flex items-center gap-2 px-4 py-1.5 bg-cyan-400/10 text-cyan-300 text-xs sm:text-sm font-semibold tracking-wider uppercase rounded-full border border-cyan-400/20 mb-5 shadow-inner animate-pulse">
              <AlertTriangle size={14} className="text-red-400" />
              <span>Security AI Face Recognition System</span>
            </span>
            <h1 className="text-3xl sm:text-5xl md:text-6xl font-black text-white mb-4 tracking-tight leading-tight">
              ระบบ AI สแกนใบหน้า &amp; สะกดรอยผู้ต้องสงสัย
            </h1>
            <p className="text-lg sm:text-2xl text-slate-300 font-medium mb-8">
              ดร.วิชชา ฉิมพลี | มหาวิทยาลัยสวนดุสิต
            </p>

            <div className="flex flex-wrap justify-center items-center gap-3 sm:gap-4">
              <div className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold">
                <Award size={18} className="text-amber-400" />
                <span>{stats.totalActivities} กิจกรรม</span>
              </div>
              <div className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold">
                <ImageIcon size={18} className="text-cyan-400" />
                <span>{stats.totalImages.toLocaleString()} รูปภาพ</span>
              </div>
              <div className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold">
                <Calendar size={18} className="text-emerald-400" />
                <span>พ.ศ. {stats.minYear} - {stats.maxYear}</span>
              </div>
              <div className="flex items-center gap-2 px-4 py-2 bg-red-500/20 backdrop-blur-md rounded-2xl border border-red-400/30 text-red-300 text-xs sm:text-sm font-bold shadow-lg shadow-red-950/20">
                <ShieldAlert size={18} className="text-red-400" />
                <span>InsightFace AI Engine (ArcFace)</span>
              </div>
            </div>
          </motion.div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-6 pb-24 relative z-20">
        <div className="bg-slate-900/90 backdrop-blur-2xl rounded-[36px] p-4 sm:p-8 md:p-12 shadow-2xl shadow-slate-950/80 border border-slate-800">
          <SecurityScanner />
        </div>
      </main>

      <footer className="bg-slate-950 border-t border-slate-900 py-10">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-slate-500 text-sm">
            © ระบบ AI สแกนใบหน้า: ดร.วิชชา ฉิมพลี | มหาวิทยาลัยสวนดุสิต
          </p>
        </div>
      </footer>

      {/* Modal สำหรับดูภาพอื่นๆ ในกิจกรรม (คลิกการ์ดเพื่อเปิด) */}
      <DetailModal />
    </div>
  );
};

export default Security;
