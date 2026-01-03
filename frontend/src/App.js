import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Meta-ball component for the zero point animation
const MetaBall = ({ id, x, y, size, opacity, onAnimationComplete }) => {
  return (
    <div
      className="meta-ball"
      style={{
        left: `${x}%`,
        top: `${y}%`,
        width: `${size}px`,
        height: `${size}px`,
        opacity: opacity,
        background: `radial-gradient(circle, rgba(255, 215, 0, ${opacity}) 0%, rgba(255, 215, 0, ${opacity * 0.5}) 40%, transparent 70%)`,
        borderRadius: '50%',
        position: 'absolute',
        filter: 'blur(8px)',
        transform: 'translate(-50%, -50%)',
        animation: `metaBallFloat${id} ${3 + (id % 3)}s ease-in-out infinite`,
        pointerEvents: 'none',
      }}
    />
  );
};

// Sacred geometry symbols for the background
const SacredSymbol = ({ symbol, x, y, rotation, size }) => {
  return (
    <div
      className="sacred-symbol"
      style={{
        position: 'absolute',
        left: `${x}%`,
        top: `${y}%`,
        transform: `translate(-50%, -50%) rotate(${rotation}deg)`,
        fontSize: `${size}px`,
        color: 'rgba(255, 215, 0, 0.3)',
        textShadow: '0 0 10px rgba(255, 215, 0, 0.5)',
        animation: 'symbolPulse 4s ease-in-out infinite',
        pointerEvents: 'none',
      }}
    >
      {symbol}
    </div>
  );
};

function App() {
  const [metaBalls, setMetaBalls] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [zeroPointFound, setZeroPointFound] = useState(false);
  const [result, setResult] = useState(null);
  const [showResult, setShowResult] = useState(false);
  const [allStates, setAllStates] = useState([]);
  const [sacredSymbols, setSacredSymbols] = useState([]);
  const [visibleSections, setVisibleSections] = useState(0);
  const [searchTextVisible, setSearchTextVisible] = useState(true);

  useEffect(() => {
    // Generate sacred symbols for background
    const symbols = ['◊', '△', '▽', '⬟', '◯', '⬢', '✦', '⟐'];
    const generatedSymbols = [];
    
    for (let i = 0; i < 15; i++) {
      generatedSymbols.push({
        id: i,
        symbol: symbols[Math.floor(Math.random() * symbols.length)],
        x: Math.random() * 100,
        y: Math.random() * 100,
        rotation: Math.random() * 360,
        size: 20 + Math.random() * 30,
      });
    }
    setSacredSymbols(generatedSymbols);

    // Generate initial meta-balls
    generateMetaBalls();
    
    // Fetch all states
    fetchAllStates();
  }, []);

  // Progressive reveal effect when result shows
  useEffect(() => {
    if (!showResult || !result) return;
    
    setVisibleSections(0);
    const revealTimer = setInterval(() => {
      setVisibleSections(prev => {
        if (prev >= 10) { // Reduced from 12 to 10
          clearInterval(revealTimer);
          return prev;
        }
        return prev + 1;
      });
    }, 1000); // Consistent timing

    return () => clearInterval(revealTimer);
  }, [showResult, result]);

  const generateMetaBalls = () => {
    const balls = [];
    for (let i = 0; i < 8; i++) {
      balls.push({
        id: i,
        x: 20 + Math.random() * 60,
        y: 20 + Math.random() * 60,
        size: 80 + Math.random() * 40,
        opacity: 0.3 + Math.random() * 0.4,
      });
    }
    setMetaBalls(balls);
  };

  const fetchAllStates = async () => {
    try {
      const response = await axios.get(`${API}/states`);
      setAllStates(response.data.states || response.data);
    } catch (error) {
      console.error('Error fetching states:', error);
    }
  };

  const handleZeroPointSearch = async () => {
    if (isSearching) return;
    
    setIsSearching(true);
    setZeroPointFound(false);
    setShowResult(false);
    setSearchTextVisible(true);

    // Animate meta-balls converging to center
    const centerX = 50;
    const centerY = 50;
    
    // Create converging animation
    const convergingBalls = metaBalls.map((ball, index) => ({
      ...ball,
      x: centerX + (Math.cos((index / metaBalls.length) * 2 * Math.PI) * 10),
      y: centerY + (Math.sin((index / metaBalls.length) * 2 * Math.PI) * 10),
      size: 60,
      opacity: 0.8,
    }));
    
    setMetaBalls(convergingBalls);

    // Hide search text before completion
    setTimeout(() => {
      setSearchTextVisible(false);
    }, 2000);

    // Simulate zero point discovery
    setTimeout(() => {
      setZeroPointFound(true);
      
      // Get random state
      const randomState = allStates[Math.floor(Math.random() * allStates.length)];
      
      if (randomState) {
        const divinationResult = {
          id: `divination-${Date.now()}`,
          user_situation: "Hledání bodu nula - propojení s celkem",
          inner_state: randomState,
          timestamp: new Date().toISOString()
        };
        
        setResult(divinationResult);
        
        setTimeout(() => {
          setShowResult(true);
          setIsSearching(false);
        }, 1000);
      }
    }, 3000);
  };

  const resetOracle = () => {
    setShowResult(false);
    setResult(null);
    setZeroPointFound(false);
    setVisibleSections(0);
    setSearchTextVisible(true);
    generateMetaBalls();
  };

  if (showResult && result) {
    const { 
      title, 
      frequency, 
      core, 
      essence, 
      experience, 
      canon, 
      catharsis, 
      oxymoron, 
      reality, 
      irony, 
      sarcasm, 
      story, 
      storySummary 
    } = result.inner_state;

    return (
      <div className="min-h-screen mystical-oracle-bg overflow-hidden relative flex items-center justify-center p-6">
        {/* Background elements */}
        <div 
          className="fixed inset-0 opacity-20 bg-cover bg-center bg-no-repeat"
          style={{ 
            backgroundImage: `url('https://images.unsplash.com/photo-1444703686981-a3abbc4d4fe3?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDJ8MHwxfHNlYXJjaHwzfHxteXN0aWNhbHxlbnwwfHx8fDE3NTI5NzcyMDB8MA&ixlib=rb-4.1.0&q=85')` 
          }}
        />

        {/* Sacred symbols - dimmed during result */}
        {sacredSymbols.map((symbol) => (
          <SacredSymbol
            key={symbol.id}
            symbol={symbol.symbol}
            x={symbol.x}
            y={symbol.y}
            rotation={symbol.rotation}
            size={symbol.size * 0.7}
          />
        ))}

        {/* Central result display with animated border */}
        <div className="wireframe-container">
          <div className="w-full max-w-7xl mx-auto">
            {/* Wireframe grid layout */}
            <div className="wireframe-grid">
              
              {/* Top row - Title area */}
              <div className="wireframe-section title-section col-span-3">
                {visibleSections >= 1 && (
                  <div className="result-section animate-fade-in-up">
                    <div className="text-center">
                      <div className="text-6xl mb-3 text-yellow-400 animate-pulse">◯</div>
                      <h2 className="text-4xl font-bold text-yellow-300 mb-2">{title}</h2>
                      <p className="text-emerald-300 text-lg">#{result.inner_state.number} • {frequency}</p>
                    </div>
                  </div>
                )}
              </div>

              {/* Left column */}
              <div className="wireframe-section left-section">
                {visibleSections >= 2 && (
                  <div className="result-section animate-fade-in-left space-y-4">
                    <div className="section-box">
                      <h3 className="section-title">💎 Jádro</h3>
                      <p className="section-content">{core}</p>
                    </div>
                  </div>
                )}
                
                {visibleSections >= 4 && (
                  <div className="result-section animate-fade-in-left" style={{animationDelay: '0.3s'}}>
                    <div className="section-box">
                      <h3 className="section-title">🎯 Cesta</h3>
                      <p className="section-content">{experience}</p>
                    </div>
                  </div>
                )}

                {visibleSections >= 6 && (
                  <div className="result-section animate-fade-in-left" style={{animationDelay: '0.5s'}}>
                    <div className="section-box">
                      <h3 className="section-title">🤔 Paradox</h3>
                      <p className="section-content italic">{oxymoron}</p>
                    </div>
                  </div>
                )}
              </div>

              {/* Center - Main essence */}
              <div className="wireframe-section center-section">
                {visibleSections >= 3 && (
                  <div className="result-section animate-fade-in-scale">
                    <div className="essence-container">
                      <div className="essence-icon">
                        <span className="text-4xl">✨</span>
                      </div>
                      <h3 className="essence-title">Vnitřní podstata</h3>
                      <p className="essence-content">{essence}</p>
                    </div>
                  </div>
                )}
              </div>

              {/* Right column */}
              <div className="wireframe-section right-section">
                {visibleSections >= 5 && (
                  <div className="result-section animate-fade-in-right space-y-4">
                    <div className="section-box">
                      <h3 className="section-title">⚖️ Zákon</h3>
                      <p className="section-content">{canon}</p>
                    </div>
                  </div>
                )}

                {visibleSections >= 7 && (
                  <div className="result-section animate-fade-in-right" style={{animationDelay: '0.4s'}}>
                    <div className="section-box">
                      <h3 className="section-title">⚡ Transformace</h3>
                      <p className="section-content">{catharsis}</p>
                    </div>
                  </div>
                )}

                {visibleSections >= 9 && (
                  <div className="result-section animate-fade-in-right" style={{animationDelay: '0.6s'}}>
                    <div className="section-box">
                      <h3 className="section-title">📱 Realita</h3>
                      <p className="section-content">{reality}</p>
                    </div>
                  </div>
                )}
              </div>

              {/* Bottom row - Story and Irony+Sarcasm */}
              <div className="wireframe-section story-section">
                {visibleSections >= 8 && (
                  <div className="result-section animate-fade-in-up" style={{animationDelay: '0.7s'}}>
                    <div className="story-box">
                      <h3 className="section-title">📖 Příběh vašeho vnitřního stavu</h3>
                      <div className="story-content">
                        {story.split('\n').map((paragraph, index) => (
                          <p key={index} className="italic mb-3 text-gray-300">
                            {paragraph}
                          </p>
                        ))}
                        {storySummary && (
                          <div className="mt-4 pt-4 border-t border-emerald-600/50">
                            <p className="text-emerald-400 italic text-center bg-emerald-900/30 p-3 rounded-lg">
                              {storySummary}
                            </p>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}
              </div>

              <div className="wireframe-section irony-sarcasm-section">
                {visibleSections >= 9 && (
                  <div className="result-section animate-fade-in-up" style={{animationDelay: '0.8s'}}>
                    <div className="irony-sarcasm-container">
                      <div className="irony-sarcasm-item">
                        <h3>😏 Ironie</h3>
                        <p>{irony}</p>
                      </div>
                      <div className="irony-sarcasm-item">
                        <h3>🎭 Sarkazmus</h3>
                        <p>{sarcasm}</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              {/* Action button */}
              <div className="wireframe-section action-section col-span-3">
                {visibleSections >= 10 && (
                  <div className="result-section animate-fade-in-up text-center" style={{animationDelay: '0.9s'}}>
                    <button 
                      onClick={resetOracle}
                      className="new-oracle-button"
                    >
                      Nové hledání bodu nula
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen mystical-oracle-bg overflow-hidden relative">
      {/* Background mystical image with overlay */}
      <div 
        className="fixed inset-0 opacity-30 bg-cover bg-center bg-no-repeat"
        style={{ 
          backgroundImage: `url('https://images.unsplash.com/photo-1444703686981-a3abbc4d4fe3?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDJ8MHwxfHNlYXJjaHwzfHxteXN0aWNhbHxlbnwwfHx8fDE3NTI5NzcyMDB8MA&ixlib=rb-4.1.0&q=85')` 
        }}
      ></div>

      {/* Sacred geometry symbols */}
      {sacredSymbols.map((symbol) => (
        <SacredSymbol
          key={symbol.id}
          symbol={symbol.symbol}
          x={symbol.x}
          y={symbol.y}
          rotation={symbol.rotation}
          size={symbol.size}
        />
      ))}

      {/* Additional floating elements for richness */}
      <div className="floating-elements">
        {Array.from({length: 12}).map((_, i) => (
          <div
            key={`particle-${i}`}
            className="particle"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 4}s`,
              animationDuration: `${4 + Math.random() * 4}s`
            }}
          />
        ))}
      </div>

      {/* Header */}
      <div className="relative z-10 text-center py-12 px-4">
        <h1 className="text-6xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-yellow-400 via-emerald-400 to-teal-400 bg-clip-text text-transparent">
          Pletorian Oracle
        </h1>
        <div className="max-w-2xl mx-auto space-y-6">
          <h2 className="text-emerald-300 text-2xl md:text-3xl font-semibold">
            Hledání bodu nula
          </h2>
          <p className="text-emerald-200/90 text-lg md:text-xl leading-relaxed">
            Propojení těla, mysli a duše
          </p>
          
          {/* Main instruction - emphasized */}
          <div className="bg-gradient-to-r from-emerald-800/40 to-teal-800/40 p-8 rounded-2xl border border-yellow-400/30 backdrop-blur-sm mx-4 md:mx-0">
            <p className="text-yellow-300 text-xl md:text-2xl font-semibold leading-relaxed text-center">
              Představte si svou situaci v mysli, prožij ji znovu a uchovej si pocit, který v tobě zůstává.
            </p>
            <div className="mt-4 flex items-center justify-center">
              <div className="h-0.5 w-16 bg-gradient-to-r from-transparent to-yellow-400"></div>
              <div className="mx-4 text-yellow-400/80 text-lg">◊</div>
              <div className="h-0.5 w-16 bg-gradient-to-l from-transparent to-yellow-400"></div>
            </div>
            <p className="text-emerald-300 text-lg md:text-xl font-medium mt-4 text-center">
              Klikněte na energetické pole pro objevení vašeho vnitřního stavu
            </p>
          </div>
        </div>
      </div>

      {/* Meta-balls animation area */}
      <div className="relative w-full flex-1 flex items-center justify-center" style={{paddingTop: '50px'}}>
        {/* Meta-balls */}
        {metaBalls.map((ball) => (
          <MetaBall
            key={ball.id}
            id={ball.id}
            x={ball.x}
            y={ball.y}
            size={ball.size}
            opacity={ball.opacity}
          />
        ))}

        {/* Central zero point */}
        <div 
          className={`zero-point ${isSearching ? 'searching' : ''} ${zeroPointFound ? 'found' : ''}`}
          onClick={handleZeroPointSearch}
        >
          <div className="zero-point-core">
            {zeroPointFound ? '✨' : '◯'}
          </div>
          <div className="zero-point-rings">
            <div className="ring ring-1"></div>
            <div className="ring ring-2"></div>
            <div className="ring ring-3"></div>
          </div>
        </div>

        {/* Instruction text */}
        {!isSearching && !zeroPointFound && (
          <div className="absolute top-8 right-8">
            <div className="w-8 h-8 rounded-full border-2 border-emerald-400/30 flex items-center justify-center">
              <div className="w-4 h-4 rounded-full bg-gradient-to-r from-yellow-400 to-emerald-400"></div>
            </div>
          </div>
        )}

        {/* Search overlay */}
        {isSearching && searchTextVisible && (
          <div className="absolute inset-0 flex items-center justify-center z-40">
            <div className="text-center">
              <div className="animate-pulse mb-4">
                <h3 className="text-4xl font-semibold text-emerald-300 mb-4">
                  Bod nula...
                </h3>
                <p className="text-emerald-400 text-xl mb-4">
                  Propojování...
                </p>
              </div>
              <div className="mt-8 flex justify-center">
                <div className="flex space-x-2">
                  {[0, 1, 2, 3, 4].map(i => (
                    <div
                      key={i}
                      className="w-3 h-3 bg-emerald-500 rounded-full animate-bounce"
                      style={{ animationDelay: `${i * 0.2}s` }}
                    ></div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="fixed bottom-4 left-0 right-0 text-center text-emerald-500/70 z-10">
        {/* Instruction text above footer */}
        {!isSearching && !zeroPointFound && (
          <div className="mb-4">
            <div className="bg-black/40 backdrop-blur-sm rounded-2xl p-4 border border-emerald-400/30 max-w-sm mx-auto">
              <p className="text-emerald-300 text-lg font-semibold animate-pulse mb-1">
                Klikněte na střed pro bod nula
              </p>
              <div className="flex items-center justify-center space-x-3 text-yellow-400 text-sm">
                <span className="animate-pulse">Tělo</span>
                <span className="text-emerald-400">↔</span>
                <span className="animate-pulse" style={{animationDelay: '0.5s'}}>Mysl</span>
                <span className="text-emerald-400">↔</span>
                <span className="animate-pulse" style={{animationDelay: '1s'}}>Duše</span>
              </div>
            </div>
          </div>
        )}
        
        <div className="flex items-center justify-center space-x-2 text-xs">
          <span>Cesta k osvícení</span>
          <span className="text-yellow-400">•</span>
          <span>64 vnitřních stavů</span>
          <span className="text-yellow-400">•</span>
          <span>Bod nula</span>
          <span className="text-yellow-400">•</span>
          <span>Vnitřní klid</span>
        </div>
      </div>
    </div>
  );
}

export default App;