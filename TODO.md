# TODO: Make Website Fully Functional

## 1. Database Setup and Initialization
- [ ] Run create_db.py to initialize database with sample data
- [ ] Verify all tables are created correctly
- [ ] Check sample users, shops, routes, and subscriptions are populated

## 2. Authentication and Authorization
- [ ] Test user registration with different roles (admin, distributor, driver, sales, marketing)
- [ ] Test login functionality for all user types
- [ ] Verify role-based access control for different pages
- [ ] Test logout functionality

## 3. Dashboard Features
- [ ] Verify real-time stats display (total shops, active routes, team members, today's visits)
- [x] Implement Google Maps integration for live tracking
- [ ] Add recent activity table with dynamic data
- [ ] Test quick action buttons based on user roles
- [ ] Test Google Maps integration in dashboard

## 4. Shop Management (CRUD)
- [ ] Test viewing all shops
- [ ] Test creating new shops with form validation
- [ ] Test editing existing shops
- [ ] Test deleting shops
- [ ] Verify shop coordinates and status tracking

## 5. Customer Management (CRUD)
- [ ] Test viewing all customers
- [ ] Test creating new customers
- [ ] Add missing edit and delete routes for customers
- [ ] Update customer templates if needed

## 6. Order Management
- [ ] Test viewing all orders
- [ ] Test creating new orders with shop/customer selection
- [ ] Add missing edit and delete routes for orders
- [ ] Update order templates if needed

## 7. Distributor Management (Admin Only)
- [ ] Test viewing distributors
- [ ] Test creating new distributors with subscription selection
- [ ] Add missing edit and delete routes for distributors
- [ ] Update distributor templates if needed

## 8. Route Management
- [ ] Test viewing routes based on user role
- [ ] Test creating new routes with team member assignment
- [ ] Add missing edit and delete routes for routes
- [ ] Update route templates if needed
- [x] Add directions feature to routes (Google Maps integration)
- [ ] Test directions feature in routes page

## 9. Team Member Management
- [ ] Test viewing team members
- [ ] Test adding new team members
- [ ] Add missing edit and delete routes for team members
- [ ] Update team member templates if needed

## 10. Shop Visit Recording
- [ ] Test recording visits with status updates
- [ ] Verify shop status updates after visits
- [ ] Add missing edit and delete routes for visits
- [ ] Update visit templates if needed

## 11. Subscription Management (Admin Only)
- [ ] Test viewing subscription plans
- [ ] Test creating new subscription plans
- [ ] Add missing edit and delete routes for subscriptions
- [ ] Update subscription templates if needed

## 12. Template and UI Improvements
- [ ] Update base.html navigation to include all new routes
- [ ] Ensure all forms have proper CSRF protection
- [ ] Add error handling and user feedback for all operations
- [ ] Improve responsive design and styling

## 13. Testing and Validation
- [ ] Test all CRUD operations for each entity
- [ ] Verify form validation works correctly
- [ ] Test role-based permissions across all pages
- [ ] Check for any broken links or missing templates

## 14. Final Verification
- [ ] Run the application and test all features end-to-end
- [ ] Verify no errors in console or logs
- [ ] Ensure all user roles can access their respective features
- [ ] Confirm database relationships are working correctly
