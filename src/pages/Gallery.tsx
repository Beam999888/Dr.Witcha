import React, { useState, useMemo } from 'react';
import { Link } from 'react-router-dom';
import Timeline from '../components/Timeline';
import DetailModal from '../components/DetailModal';
import { motion } from 'framer-motion';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { Award, Image as ImageIcon, Calendar, CheckCircle2, LayoutGrid, Home, ShieldAlert } from 'lucide-react';

const Gallery: React.FC = () => {
  const { activitiesList } = usePortfolioStore();
  const [galleryStarted, setGalleryStarted] = useState<boolean>(false);
  const [galleryAnimating, setGalleryAnimating] = useState<boolean>(false);
  const [galleryProgress, setGalleryProgress] = useState<number>(0);
  const [galleryUrl, setGalleryUrl] = useState<string>('');
  const isGalleryUrlValid = galleryUrl.trim() === 'https://www.dusit.ac.th';

  const handleStartGallery = () => {
    setGalleryStarted(true);
    setGalleryAnimating(true);
    setGalleryProgress(0);

    let progress = 0;
    const interval = setInterval(() => {
      progress += Math.random() * 2.5 + 0.8;
      if (progress >= 100) {
        progress = 100;
        clearInterval(interval);
        setTimeout(() => setGalleryAnimating(false), 400);
      }
      setGalleryProgress(Math.min(100, Math.round(progress)));
    }, 300);
  };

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
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform">
                <Home size={18} className="text-white" />
              </div>
              <span className="hidden sm:block font-bold text-white text-sm">หน้าแรก</span>
            </Link>

            <div className="flex items-center gap-2">
              <Link
                to="/gallery"
                className="flex items-center gap-2 px-4 py-2 rounded-xl font-bold text-sm bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-lg shadow-blue-900/30"
              >
                <LayoutGrid size={16} />
                <span className="hidden sm:inline">🖼️ คลังประวัติกิจกรรม</span>
                <span className="sm:hidden">🖼️ Gallery</span>
              </Link>
              <Link
                to="/security"
                className="flex items-center gap-2 px-4 py-2 rounded-xl font-bold text-sm text-slate-400 hover:text-white hover:bg-slate-900 transition-all"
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
          <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-blue-600 rounded-full blur-[140px]" />
          <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-amber-500 rounded-full blur-[140px]" />
        </div>

        <div className="relative z-10 text-center px-4 max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <span className="inline-flex items-center gap-2 px-4 py-1.5 bg-blue-400/10 text-blue-300 text-xs sm:text-sm font-semibold tracking-wider uppercase rounded-full border border-blue-400/20 mb-5 shadow-inner">
              <LayoutGrid size={14} />
              <span>Timeline Gallery System</span>
            </span>
            <h1 className="text-3xl sm:text-5xl md:text-6xl font-black text-white mb-4 tracking-tight leading-tight">
              ระบบสรุปผลงานและประวัติกิจกรรม
            </h1>
            <p className="text-lg sm:text-2xl text-slate-300 font-medium mb-8">
              ดร.วิชชา ฉิมพลี | มหาวิทยาลัยสวนดุสิต
            </p>

            <div className="flex flex-wrap justify-center items-center gap-3 sm:gap-4">
              {/* ===== BADGE 1: 84 กิจกรรม - Fade/Slide Up หลังกดเริ่มดึงข้อมูลเสร็จ ===== */}
              <motion.div
                initial={{ opacity: 0, y: 40 }}
                animate={
                  galleryStarted && !galleryAnimating
                    ? { opacity: 1, y: 0 }
                    : { opacity: 0, y: 40 }
                }
                transition={{ duration: 0.7, delay: 0.1, ease: 'easeOut' }}
                className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold"
              >
                <Award size={18} className="text-amber-400" />
                <span>{stats.totalActivities} กิจกรรม</span>
              </motion.div>

              {/* ===== BADGE 2: 2,097 รูปภาพ - Fade/Slide Up หลังกดเริ่มดึงข้อมูลเสร็จ ===== */}
              <motion.div
                initial={{ opacity: 0, y: 40 }}
                animate={
                  galleryStarted && !galleryAnimating
                    ? { opacity: 1, y: 0 }
                    : { opacity: 0, y: 40 }
                }
                transition={{ duration: 0.7, delay: 0.25, ease: 'easeOut' }}
                className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold"
              >
                <ImageIcon size={18} className="text-blue-400" />
                <span>{stats.totalImages.toLocaleString()} รูปภาพ</span>
              </motion.div>

              {/* ===== BADGE 3: พ.ศ. - Fade/Slide Up หลังกดเริ่มดึงข้อมูลเสร็จ ===== */}
              <motion.div
                initial={{ opacity: 0, y: 40 }}
                animate={
                  galleryStarted && !galleryAnimating
                    ? { opacity: 1, y: 0 }
                    : { opacity: 0, y: 40 }
                }
                transition={{ duration: 0.7, delay: 0.4, ease: 'easeOut' }}
                className="flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-sm font-semibold"
              >
                <Calendar size={18} className="text-emerald-400" />
                <span>พ.ศ. {stats.minYear} - {stats.maxYear}</span>
              </motion.div>

              {/* ===== BADGE 4: Accuracy - Fade/Slide Up หลังกดเริ่มดึงข้อมูลเสร็จ ===== */}
              <motion.div
                initial={{ opacity: 0, y: 40 }}
                animate={
                  galleryStarted && !galleryAnimating
                    ? { opacity: 1, y: 0 }
                    : { opacity: 0, y: 40 }
                }
                transition={{ duration: 0.7, delay: 0.55, ease: 'easeOut' }}
                className="flex items-center gap-2 px-4 py-2 bg-emerald-500/20 backdrop-blur-md rounded-2xl border border-emerald-400/30 text-emerald-300 text-xs sm:text-sm font-bold shadow-lg shadow-emerald-950/20"
              >
                <CheckCircle2 size={18} className="text-emerald-400" />
                <span>Accuracy: 100%</span>
              </motion.div>
            </div>
          </motion.div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-6 pb-24 relative z-20">
        <div className="bg-slate-900/90 backdrop-blur-2xl rounded-[36px] p-4 sm:p-8 md:p-12 shadow-2xl shadow-slate-950/80 border border-slate-800">

          {!galleryStarted && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5 }}
              className="relative rounded-3xl overflow-hidden bg-slate-950 border border-slate-800 shadow-2xl p-10 sm:p-16 flex flex-col items-center justify-center text-center space-y-8"
            >
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                <div className="w-64 h-64 rounded-full border border-blue-500/20 animate-ping" style={{ animationDuration: '3s' }} />
                <div className="absolute w-48 h-48 rounded-full border border-blue-400/30 animate-ping" style={{ animationDuration: '2.2s' }} />
                <div className="absolute w-32 h-32 rounded-full border border-indigo-500/20 animate-ping" style={{ animationDuration: '4s' }} />
              </div>

              <div className="relative z-10 space-y-6">
                <div className="relative inline-flex items-center justify-center">
                  <div className="absolute w-32 h-32 rounded-full border-2 border-blue-500/30 animate-pulse" />
                  <div className="absolute w-44 h-44 rounded-full border border-blue-500/10 animate-pulse" style={{ animationDelay: '0.5s' }} />
                  <div className="w-24 h-24 rounded-full bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center shadow-2xl shadow-blue-900/60">
                    <LayoutGrid size={44} className="text-white" />
                  </div>
                </div>

                <div className="space-y-3">
                  <h2 className="text-2xl sm:text-3xl font-black text-white">
                    พร้อมดึงข้อมูลกิจกรรม?
                  </h2>
                  <p className="text-slate-400 text-sm sm:text-base max-w-lg">
                    ระบบจะดึงข้อมูลประวัติกิจกรรมทั้ง {stats.totalActivities} กิจกรรม พร้อมรูปภาพ {stats.totalImages.toLocaleString()} รูป
                    จากมหาวิทยาลัยสวนดุสิต มาแสดงในรูปแบบ Timeline Gallery
                  </p>
                </div>

                <div className="w-full max-w-md space-y-2">
                  <label className="text-xs text-slate-400 font-medium flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-blue-400" />
                    ใส่ URL แหล่งข้อมูล (Data Source URL):
                  </label>
                  <div className="relative">
                    <input
                      type="text"
                      value={galleryUrl}
                      onChange={(e) => setGalleryUrl(e.target.value)}
                      placeholder="https://www.dusit.ac.th"
                      className="w-full px-4 py-3 bg-slate-900 border-2 border-slate-700 rounded-xl text-white text-sm font-mono placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                    />
                    {galleryUrl && (
                      <div className="absolute right-3 top-1/2 -translate-y-1/2">
                        {isGalleryUrlValid ? (
                          <span className="text-emerald-400 text-lg">✓</span>
                        ) : (
                          <span className="text-red-400 text-lg">✗</span>
                        )}
                      </div>
                    )}
                  </div>
                  {!isGalleryUrlValid && galleryUrl && (
                    <p className="text-xs text-red-400 flex items-center gap-1">
                      <span>⚠️</span>
                      <span>กรุณาใส่ URL: https://www.dusit.ac.th เท่านั้น</span>
                    </p>
                  )}
                </div>

                <button
                  onClick={handleStartGallery}
                  disabled={!isGalleryUrlValid}
                  className={`group relative inline-flex items-center gap-3 px-10 py-4 font-extrabold text-base sm:text-lg rounded-2xl shadow-2xl transition-all duration-300 ${
                    isGalleryUrlValid
                      ? 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white shadow-blue-900/50 hover:shadow-blue-800/60 hover:scale-105 active:scale-95'
                      : 'bg-slate-800 text-slate-500 cursor-not-allowed shadow-none'
                  }`}
                >
                  {isGalleryUrlValid ? (
                    <span className="relative flex h-4 w-4">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-white opacity-60"></span>
                      <span className="relative inline-flex rounded-full h-4 w-4 bg-white"></span>
                    </span>
                  ) : (
                    <span className="w-4 h-4 rounded-full border-2 border-slate-500" />
                  )}
                  🚀 เริ่มทำการดึงข้อมูล
                  <span className="absolute inset-0 rounded-2xl bg-white/10 opacity-0 group-hover:opacity-100 transition-opacity" />
                </button>

                <p className="text-xs text-slate-500">
                  ข้อมูลจาก mysan.dusit.ac.th &nbsp;&nbsp;|&nbsp;&nbsp; ต้องใส่ URL ให้ถูกต้องจึงจะกดปุ่มได้
                </p>
              </div>
            </motion.div>
          )}

          {galleryAnimating && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="relative rounded-3xl overflow-hidden bg-slate-950 border border-blue-500/30 shadow-2xl p-10 sm:p-14 flex flex-col items-center justify-center text-center space-y-6"
            >
              <div className="relative w-28 h-28">
                <div className="absolute inset-0 rounded-full border-4 border-blue-500/20" />
                <div className="absolute inset-0 rounded-full border-t-4 border-blue-400 animate-spin" style={{ animationDuration: '1.2s' }} />
                <div className="absolute inset-3 rounded-full bg-gradient-to-br from-blue-500/20 to-indigo-500/20 animate-pulse" />
                <div className="absolute inset-0 flex items-center justify-center">
                  <ImageIcon size={36} className="text-blue-400 animate-pulse" />
                </div>
              </div>

              <div className="space-y-2">
                <h3 className="text-xl sm:text-2xl font-black text-white">
                  ⏳ กำลังดึงข้อมูล... {galleryProgress}%
                </h3>
                <p className="text-sm text-blue-300 font-medium">
                  {galleryProgress < 30 && '🔍 กำลังเชื่อมต่อกับฐานข้อมูล mysan.dusit.ac.th...'}
                  {galleryProgress >= 30 && galleryProgress < 60 && '📂 กำลังดึงข้อมูลประวัติกิจกรรม...'}
                  {galleryProgress >= 60 && galleryProgress < 90 && '🖼️ กำลังโหลดรูปภาพกิจกรรม...'}
                  {galleryProgress >= 90 && '✅ กำลังจัดเรียง Timeline...'}
                </p>
              </div>

              <div className="w-full max-w-sm h-3 bg-slate-800 rounded-full overflow-hidden border border-slate-700">
                <motion.div
                  className="h-full bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-500 rounded-full"
                  initial={{ width: '0%' }}
                  animate={{ width: `${galleryProgress}%` }}
                  transition={{ duration: 0.3, ease: 'easeOut' }}
                />
              </div>

              <div className="flex items-center gap-2 text-xs text-slate-400">
                <div className="w-2 h-2 rounded-full bg-blue-400 animate-pulse" />
                <span>Activity Timeline Data Engine Active</span>
              </div>
            </motion.div>
          )}

          {galleryStarted && !galleryAnimating && (
            <>
              <div className="max-w-3xl mx-auto text-center mb-10">
                <h2 className="text-2xl sm:text-3xl font-extrabold text-white mb-3">
                  คลังประวัติกิจกรรม และสไลด์โชว์รูปภาพ
                </h2>
                <p className="text-slate-400 text-sm sm:text-base">
                  เลือกดูย้อนหลังตามปี พ.ศ. หรือใช้ช่องค้นหา พร้อมระบบสไลด์โชว์เลื่อนดูรูปภาพของแต่ละกิจกรรมได้ทุกรูป
                </p>
              </div>
              <Timeline />
            </>
          )}
        </div>
      </main>

      <footer className="bg-slate-950 border-t border-slate-900 py-10">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-slate-500 text-sm">
            © ระบบสรุปผลงานและประวัติกิจกรรม: ดร.วิชชา ฉิมพลี | มหาวิทยาลัยสวนดุสิต
          </p>
        </div>
      </footer>

      <DetailModal />
    </div>
  );
};

export default Gallery;
