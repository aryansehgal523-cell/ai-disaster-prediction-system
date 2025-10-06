import React from 'react';

const About: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      <div className="container mx-auto px-4 py-12">
        {/* Header Section */}
        <div className="text-center mb-16 fade-in">
          <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-600 via-purple-600 to-indigo-600 bg-clip-text text-transparent mb-6">
            About This Project
          </h1>
          <div className="w-24 h-1 bg-gradient-to-r from-blue-500 to-purple-500 mx-auto rounded-full"></div>
        </div>

        {/* Developer Section */}
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-2xl shadow-xl overflow-hidden mb-12 slide-in">
            <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-8 text-white">
              <div className="flex items-center space-x-6">
                <div className="w-24 h-24 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
                  <span className="text-3xl font-bold">AS</span>
                </div>
                <div>
                  <h2 className="text-3xl font-bold mb-2">Aryan Sehgal</h2>
                  <p className="text-xl text-blue-100">Final Year B.Tech Student</p>
                  <p className="text-lg text-blue-200">Computer Science & Engineering</p>
                  <p className="text-base text-blue-300">Specialization in Data Science</p>
                </div>
              </div>
            </div>

            <div className="p-8">
              <div className="grid md:grid-cols-2 gap-8">
                <div>
                  <h3 className="text-2xl font-semibold mb-4 text-gray-800">About the Developer</h3>
                  <p className="text-gray-600 leading-relaxed mb-4">
                    As a final year Computer Science Engineering student with a specialization in Data Science, 
                    I am passionate about leveraging cutting-edge technology to solve real-world problems. 
                    This disaster prediction system represents the intersection of my academic knowledge and 
                    practical application of machine learning and web development.
                  </p>
                  <p className="text-gray-600 leading-relaxed">
                    My expertise spans across machine learning algorithms, data analysis, full-stack development, 
                    and creating intelligent systems that can make a positive impact on society.
                  </p>
                </div>

                <div>
                  <h3 className="text-2xl font-semibold mb-4 text-gray-800">Skills & Expertise</h3>
                  <div className="space-y-3">
                    <div className="flex items-center space-x-3">
                      <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
                      <span className="text-gray-700">Machine Learning & AI</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <span className="w-2 h-2 bg-purple-500 rounded-full"></span>
                      <span className="text-gray-700">Data Science & Analytics</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <span className="w-2 h-2 bg-indigo-500 rounded-full"></span>
                      <span className="text-gray-700">Full-Stack Development</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
                      <span className="text-gray-700">Python & JavaScript</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <span className="w-2 h-2 bg-purple-500 rounded-full"></span>
                      <span className="text-gray-700">React & FastAPI</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Project Information */}
          <div className="grid md:grid-cols-2 gap-8 mb-12">
            <div className="bg-white rounded-xl shadow-lg p-8 fade-in">
              <div className="text-center mb-6">
                <div className="w-16 h-16 bg-gradient-to-r from-red-500 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M12.395 2.553a1 1 0 00-1.45-.385c-.345.23-.614.558-.822.88-.214.33-.403.713-.57 1.116-.334.804-.614 1.768-.84 2.734a31.365 31.365 0 00-.613 3.58 2.64 2.64 0 01-.945-1.067c-.328-.68-.398-1.534-.398-2.654A1 1 0 005.05 6.05 6.981 6.981 0 003 11a7 7 0 1011.95-4.95c-.592-.591-.98-.985-1.348-1.467-.363-.476-.724-1.063-1.207-2.03zM12.12 15.12A3 3 0 017 13s.879.5 2.5.5c0-1 .5-4 1.25-4.5.5 1 .786 1.293 1.371 1.879A2.99 2.99 0 0113 13a2.99 2.99 0 01-.879 2.121z" clipRule="evenodd" />
                  </svg>
                </div>
                <h3 className="text-2xl font-bold text-gray-800 mb-2">Wildfire Prediction</h3>
                <p className="text-gray-600">Advanced AI models analyze satellite imagery, weather patterns, and vegetation data to predict wildfire risks with high accuracy.</p>
              </div>
            </div>

            <div className="bg-white rounded-xl shadow-lg p-8 fade-in">
              <div className="text-center mb-6">
                <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M5.05 3.636a1 1 0 010 1.414 7 7 0 000 9.9 1 1 0 11-1.414 1.414 9 9 0 010-12.728 1 1 0 011.414 0zm9.9 0a1 1 0 011.414 0 9 9 0 010 12.728 1 1 0 11-1.414-1.414 7 7 0 000-9.9 1 1 0 010-1.414zM7.879 6.464a1 1 0 010 1.414 3 3 0 000 4.243 1 1 0 11-1.415 1.414 5 5 0 010-7.07 1 1 0 011.415 0zm4.242 0a1 1 0 011.415 0 5 5 0 010 7.072 1 1 0 01-1.415-1.415 3 3 0 000-4.242 1 1 0 010-1.415zM10 8a2 2 0 100 4 2 2 0 000-4z" clipRule="evenodd" />
                  </svg>
                </div>
                <h3 className="text-2xl font-bold text-gray-800 mb-2">Flood Prediction</h3>
                <p className="text-gray-600">Sophisticated algorithms process meteorological data, elevation maps, and hydrological patterns to forecast flood probabilities.</p>
              </div>
            </div>
          </div>

          {/* Technology Stack */}
          <div className="bg-white rounded-xl shadow-lg p-8 slide-in">
            <h3 className="text-3xl font-bold text-center mb-8 text-gray-800">Technology Stack</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              <div className="text-center p-4 rounded-lg bg-gray-50 hover:bg-blue-50 transition-colors duration-300">
                <div className="text-2xl font-bold text-blue-600 mb-2">React</div>
                <p className="text-sm text-gray-600">Frontend Framework</p>
              </div>
              <div className="text-center p-4 rounded-lg bg-gray-50 hover:bg-green-50 transition-colors duration-300">
                <div className="text-2xl font-bold text-green-600 mb-2">FastAPI</div>
                <p className="text-sm text-gray-600">Backend API</p>
              </div>
              <div className="text-center p-4 rounded-lg bg-gray-50 hover:bg-yellow-50 transition-colors duration-300">
                <div className="text-2xl font-bold text-yellow-600 mb-2">Python</div>
                <p className="text-sm text-gray-600">Core Language</p>
              </div>
              <div className="text-center p-4 rounded-lg bg-gray-50 hover:bg-purple-50 transition-colors duration-300">
                <div className="text-2xl font-bold text-purple-600 mb-2">AI/ML</div>
                <p className="text-sm text-gray-600">Prediction Models</p>
              </div>
            </div>
          </div>

          {/* Contact Section */}
          <div className="text-center mt-12 fade-in">
            <h3 className="text-2xl font-bold text-gray-800 mb-4">Get In Touch</h3>
            <p className="text-gray-600 mb-6">
              Interested in collaborating or learning more about this project? Feel free to reach out!
            </p>
            <div className="flex justify-center space-x-4">
              <button className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-6 py-3 rounded-lg hover:shadow-lg transition-all duration-300 transform hover:-translate-y-1">
                Connect on LinkedIn
              </button>
              <button className="bg-gray-800 text-white px-6 py-3 rounded-lg hover:shadow-lg transition-all duration-300 transform hover:-translate-y-1">
                View on GitHub
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default About;