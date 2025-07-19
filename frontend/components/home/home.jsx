import "./home.css";
import Navbar from "../navbar/navbar";
import RecentCourses from "../courserelated/recent_couses";

const Home = () => {
  return (
    <>
      <div className="home-body">
        <Navbar/>
        <div className="home-content">
          <h1>KyoiVue: Learn in your own Style</h1>
          <div className="home-top">
            <video  controls>
              <source src="your-video.mp4" type="video/mp4" />
              Your browser does not support the video tag.
            </video>
            <p>
              Upload what you want to learn
              <br /> Tell us your hobbies and favorites shows
              <br /> We will teach you according to your pace and Style
              <br /> Find Courses of your choice
            </p>
          </div>
          <div className="home-bottom">
            <h1>Most recent Courses</h1>
            <RecentCourses showclass={true} />
          </div>
        </div>       
      </div>
    </>
  );
}
export default Home;