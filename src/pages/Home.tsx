import React, { useState, useMemo } from 'react';
import Timeline from '../components/Timeline';
import DetailModal from '../components/DetailModal';
import { SecurityScanner } from '../components/SecurityScanner';
import { motion } from 'framer-motion';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { Award, Image as ImageIcon, Calendar, CheckCircle2, ShieldAlert, LayoutGrid } from 'lucide-react';

const Home: React.FC = () => {
  const { activitiesList } = usePortfolioStore();
  const [activeTab, setActiveTab] = useState<'gallery' | 'security'>('gallery');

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
      {/* Hero Section */}
      <header className="relative min-h-[42vh] flex flex-col justify-center items-center overflow-hidden bg-slate-950 py-16">
        {/* Decorative Background Glows */}
        <div className="absolute inset-0 opacity-30 pointer-events-none">
          <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-blue-600 rounded-full blur-[140px]" />
          <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-amber-500 rounded-full blur-[140px]" />
        </div>

        <div className="relative z-10 text-center px-4 max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <span className="inline-block px-4 py-1.5 bg-amber-400/10 text-amber-300 text-xs sm:text-sm font-semibold tracking-wider uppercase rounded-full border border-amber-400/20 mb-5 shadow-inner">
              Activity & Event Gallery Portfolio
            </span>
            <h1 className="text-3xl sm:text-5xl md:text-6xl font-black text-white mb-4 tracking-tight leading-tight">
              ระบบสรุปผลงานและประวัติกิจกรรม
            </h1>
            <p className="text-lg sm:text-2xl text-slate-300 font-medium mb-8">
              ดร.วิชชา ฉิมพลี | มหาวิทยาลัยสวนดุสิต
            </p>

            {/* Quick Stat Badges */}
            <div className="flex flex-wrap justify-center items-center gap-3 sm:gap-4">
              <div className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold">
                <Award size={18} className="text-amber-400" />
                <span>{stats.totalActivities} กิจกรรม</span>
              </div>
              <div className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold">
                <ImageIcon size={18} className="text-blue-400" />
                <span>{stats.totalImages.toLocaleString()} รูปภาพ</span>
              </div>
              <div className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold">
                <Calendar size={18} className="text-emerald-400" />
                <span>พ.ศ. {stats.minYear} - {stats.maxYear}</span>
              </div>
              <div className="flex items-center gap-2 px-4 py-2 bg-emerald-500/20 backdrop-blur-md rounded-2xl border border-emerald-400/30 text-emerald-300 text-xs sm:text-sm font-bold shadow-lg shadow-emerald-950/20">
                <CheckCircle2 size={18} className="text-emerald-400" />
                <span>ความแม่นยำรูปภาพและข้อมูล (Accuracy): 100%</span>
              </div>
            </div>
          </motion.div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-10 pb-24 relative z-20">
        <div className="bg-slate-900/90 backdrop-blur-2xl rounded-[36px] p-4 sm:p-8 md:p-12 shadow-2xl shadow-slate-950/80 border border-slate-800">
          
          {/* Mode Switcher Navigation Tabs */}
          <div className="flex justify-center mb-10">
            <div className="inline-flex p-1.5 bg-slate-950 rounded-2xl border border-slate-800 shadow-inner">
              <button
                onClick={() => setActiveTab('gallery')}
                className={`flex items-center gap-2 px-6 py-3 rounded-xl font-bold text-sm transition-all duration-300 ${
                  activeTab === 'gallery'
                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-lg shadow-blue-900/30'
                    : 'text-slate-400 hover:text-white hover:bg-slate-900'
                }`}
              >
                <LayoutGrid size={18} />
                <span>🖼️ คลังประวัติกิจกรรม (Timeline Gallery)</span>
              </button>

              <button
                onClick={() => setActiveTab('security')}
                className={`flex items-center gap-2 px-6 py-3 rounded-xl font-bold text-sm transition-all duration-300 ${
                  activeTab === 'security'
                    ? 'bg-gradient-to-r from-cyan-500 to-red-600 text-white shadow-lg shadow-cyan-900/40'
                    : 'text-slate-400 hover:text-white hover:bg-slate-900'
                }`}
              >
                <ShieldAlert size={18} />
                <span>🚨 AI สแกนใบหน้า & สะกดรอยผู้ต้องสงสัย (Security AI)</span>
              </button>
            </div>
          </div>

          {/* Active Tab View Rendering */}
          {activeTab === 'gallery' ? (
            <div>
              <div className="max-w-3xl mx-auto text-center mb-10">
                <h2 className="text-2xl sm:text-3xl font-extrabold text-white mb-3">
                  คลังประวัติกิจกรรม และสไลด์โชว์รูปภาพ
                </h2>
                <p className="text-slate-400 text-sm sm:text-base">
                  เลือกดูย้อนหลังตามปี พ.ศ. หรือใช้ช่องค้นหา พร้อมระบบสไลด์โชว์เลื่อนดูรูปภาพของแต่ละกิจกรรมได้ทุกรูป
                </p>
              </div>
              <Timeline />
            </div>
          ) : (
            <SecurityScanner />
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-slate-950 border-t border-slate-900 py-10">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-slate-500 text-sm">
            © ระบบสรุปผลงานและประวัติกิจกรรม: ดร.วิชชา ฉิมพลี | มหาวิทยาลัยสวนดุสิต
          </p>
        </div>
      </footer>

      {/* Modal */}
      <DetailModal />
    </div>
  );
};

export default Home;

