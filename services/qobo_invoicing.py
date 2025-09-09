#!/usr/bin/env python3
"""
Servicio de Facturación Automática con Qobo
Integra los datos de pagos del subscription_manager con el facturador web usando Chromium
"""

import os
import sys
import time
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
from models.base import SessionLocal
from models.payment import Payment
from models.subscription import Subscription
from models.client import Client
from models.plan import Plan
import time
import base64

logger = logging.getLogger(__name__)

class QoboInvoicingService:
    """Servicio para automatizar la facturación en Qobo usando datos de pagos"""
    
    def __init__(self):
        self.load_config()
    
    def load_config(self):
        """Carga configuración desde archivo"""
        config_file = Path("config") / "qobo_credentials.json"
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    domain = config.get('domain', 'empresa')
                    self.qobo_url = f"https://{domain}.qobo.pe"
                    self.credentials = {
                        "email": config.get('email', ''),
                        "password": base64.b64decode(config.get('password', '').encode()).decode()
                    }
                    logger.info(f"Configuración Qobo cargada: {self.qobo_url}")
            except Exception as e:
                logger.error(f"Error cargando configuración Qobo: {e}")
                self.set_default_config()
        else:
            logger.warning("Archivo de configuración Qobo no encontrado")
            self.set_default_config()
    
    def set_default_config(self):
        """Establece configuración por defecto"""
        self.qobo_url = "https://empresa.qobo.pe"
        self.credentials = {
            "email": "",
            "password": ""
        }
        
    def check_playwright_installation(self) -> bool:
        """Verifica si Playwright está instalado"""
        try:
            from playwright.sync_api import sync_playwright
            return True
        except ImportError:
            logger.error("Playwright no está instalado")
            return False
    
    def extract_payment_data(self, payment) -> Dict:
        """Extrae los datos del pago para la facturación"""
        try:
            # Obtener datos del cliente
            client = payment.client
            subscription = payment.subscription
            
            # Datos básicos del cliente
            client_data = {
                "business_name": client.business_name or "",
                "contact_name": client.legal_representative or client.business_name or "",
                "email": client.email or "",
                "phone": client.phone or "",
                "address": client.address or "",
                "tax_id": client.document_number or "",  # RUC/DNI
                "document_type": "RUC" if len(client.document_number or "") == 11 else "DNI"
            }
            
            # Calcular el ciclo de facturación
            from datetime import timedelta
            from calendar import monthrange
            
            # Obtener fecha de pago o fecha actual
            payment_date = payment.payment_date if payment.payment_date else datetime.now().date()
            
            # Calcular el período de facturación (mes completo)
            billing_day = None
            if subscription and hasattr(subscription, 'billing_day'):
                billing_day = subscription.billing_day
            
            # Si no hay billing_day o es None, usar el día del pago
            if billing_day is None:
                billing_day = payment_date.day
            
            # Inicio del ciclo
            period_start = payment_date.replace(day=billing_day) if billing_day and billing_day <= payment_date.day else payment_date
            
            # Fin del ciclo (un mes después)
            if period_start.month == 12:
                period_end = period_start.replace(year=period_start.year + 1, month=1, day=billing_day)
            else:
                # Manejar casos donde el día no existe en el siguiente mes
                next_month = period_start.month + 1
                max_day = monthrange(period_start.year, next_month)[1]
                end_day = min(billing_day, max_day)
                period_end = period_start.replace(month=next_month, day=end_day)
            
            # Nombre del mes en español
            months_spanish = {
                1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL",
                5: "MAYO", 6: "JUNIO", 7: "JULIO", 8: "AGOSTO",
                9: "SEPTIEMBRE", 10: "OCTUBRE", 11: "NOVIEMBRE", 12: "DICIEMBRE"
            }
            month_name = months_spanish.get(payment_date.month, payment_date.strftime("%B").upper())
            
            # Datos del servicio/producto
            service_data = {
                "description": f"Suscripción {subscription.plan.name}" if subscription and subscription.plan else "Servicio de Suscripción",
                "amount": float(payment.amount),
                "currency": "PEN",  # Soles peruanos
                "payment_date": payment_date.strftime("%d/%m/%Y"),
                "due_date": payment.due_date.strftime("%d/%m/%Y") if payment.due_date else "",
                "period": f"Mes de {month_name} {payment_date.year}",
                "month_name": month_name,
                "period_start": period_start.strftime("%d/%m/%Y"),
                "period_end": period_end.strftime("%d/%m/%Y")
            }
            
            # Obtener referencia del pago si existe
            reference = payment.reference if hasattr(payment, 'reference') and payment.reference else f"PAY-{payment.id:06d}"
            
            # Datos adicionales
            invoice_data = {
                "payment_id": payment.id,
                "reference": reference,
                "notes": f"Pago de suscripción - Cliente: {client.business_name}"
            }
            
            return {
                "client": client_data,
                "service": service_data,
                "invoice": invoice_data
            }
            
        except Exception as e:
            logger.error(f"Error extrayendo datos del pago: {e}")
            raise
    
    def launch_qobo_invoicing(self, payment_data: Dict, document_type: str = "invoice") -> bool:
        """Lanza el navegador y automatiza el proceso de facturación
        
        Args:
            payment_data: Datos del pago extraídos
            document_type: 'invoice' para factura, 'receipt' para boleta
        """
        if not self.check_playwright_installation():
            raise ImportError("Playwright no está instalado. Ejecute: pip install playwright && playwright install chromium")
        
        try:
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                # Configuración del navegador
                browser = p.chromium.launch(
                    headless=False,
                    args=[
                        '--window-size=1400,900',
                        '--start-maximized'
                    ]
                )
                
                context = browser.new_context(
                    viewport={'width': 1400, 'height': 900}
                )
                page = context.new_page()
                
                # Paso 1: Navegar a login
                logger.info("Navegando a Qobo login...")
                page.goto(f"{self.qobo_url}/login", timeout=30000)
                
                # Paso 2: Iniciar sesión
                logger.info("Iniciando sesión...")
                page.wait_for_selector("#email", timeout=10000)
                page.fill("#email", self.credentials["email"])
                page.fill("#password", self.credentials["password"])
                page.click("button[type='submit']")
                
                # Paso 3: Esperar dashboard
                page.wait_for_url("**/dashboard", timeout=15000)
                logger.info("Sesión iniciada exitosamente")
                
                # Paso 4: Navegar a creación de documentos
                logger.info("Navegando a creación de facturas...")
                page.goto(f"{self.qobo_url}/documents/create", timeout=30000)
                
                # Paso 5: Rellenar formulario automáticamente
                try:
                    self._fill_invoice_form(page, payment_data, document_type)
                    logger.info("✅ Formulario completado exitosamente")
                except Exception as e:
                    logger.error(f"Error en formulario: {e}")
                    logger.info("⚠️ Complete manualmente los campos faltantes")
                
                # Paso 6: Mostrar mensaje al usuario
                logger.info("Formulario pre-llenado. Complete los campos faltantes y genere la factura.")
                logger.info("🌐 NAVEGADOR PERMANECE ABIERTO - No se cerrará automáticamente")
                
                # MANTENER EL NAVEGADOR ABIERTO INDEFINIDAMENTE
                # No retornar ni cerrar - el navegador queda disponible para el usuario
                import time
                while True:
                    time.sleep(60)  # Mantener el proceso vivo
                    logger.info("🔄 Navegador activo - puede continuar trabajando en Qobo")
                
                return True
                    
        except Exception as e:
            logger.error(f"Error lanzando navegador: {e}")
            raise
    
    def _fill_invoice_form(self, page, payment_data: Dict, document_type: str = "invoice"):
        """Rellena el formulario de facturación con los datos del pago"""
        try:
            client = payment_data["client"]
            service = payment_data["service"]
            invoice = payment_data["invoice"]
            
            # Esperar a que el formulario cargue
            page.wait_for_load_state("networkidle")
            time.sleep(2)
            
            # PASO 1: Seleccionar tipo de comprobante (Factura o Boleta)
            logger.info(f"Seleccionando tipo de comprobante: {document_type}")
            
            if document_type == "receipt":  # Si es boleta
                try:
                    # Hacer clic en el selector de tipo de comprobante
                    type_selector = page.locator("div.invoice-type input.el-input__inner[placeholder='Seleccionar']")
                    type_selector.click()
                    time.sleep(0.5)
                    
                    # Seleccionar "BOLETA DE VENTA ELECTRÓNICA"
                    boleta_option = page.locator("li.el-select-dropdown__item:has-text('BOLETA DE VENTA ELECTRÓNICA')")
                    if boleta_option.is_visible():
                        boleta_option.click()
                        logger.info("Boleta seleccionada")
                except Exception as e:
                    logger.warning(f"No se pudo cambiar a boleta, continuando con factura: {e}")
            
            # PASO 2: Buscar y seleccionar cliente por número de documento
            logger.info(f"Buscando cliente con documento: {client['tax_id']}")
            
            try:
                # Hacer clic en el campo de búsqueda de cliente
                client_input = page.locator("input.el-input__inner[placeholder='Escriba el nombre o número de documento del cliente']")
                client_input.click()
                time.sleep(0.5)
                
                # Escribir el número de documento
                client_input.fill(client["tax_id"])
                time.sleep(1)  # Esperar que aparezcan las sugerencias
                
                # Seleccionar el primer resultado que coincida
                first_match = page.locator(f"li.el-select-dropdown__item:has-text('{client['tax_id']}')")
                if first_match.is_visible():
                    first_match.first.click()
                    logger.info(f"Cliente seleccionado: {client['tax_id']}")
                else:
                    # Si no hay coincidencias, presionar Enter para continuar
                    client_input.press("Enter")
                    
            except Exception as e:
                logger.error(f"Error seleccionando cliente: {e}")
                raise Exception(f"No se pudo seleccionar el cliente. Por favor, selecciónelo manualmente.")
            
            time.sleep(1)
            
            # PASO 3: Agregar producto con F2
            logger.info("Agregando producto...")
            
            try:
                # Presionar F2 para abrir el diálogo de agregar producto
                page.keyboard.press("F2")
                time.sleep(1.5)  # Esperar que se abra el diálogo
                
                # Buscar el campo de búsqueda de producto
                product_search = page.locator("input#select-width.el-input__inner[placeholder='Buscar']")
                if product_search.is_visible():
                    # Esperar 1.5 segundos como se indicó
                    time.sleep(1.5)
                    
                    # Hacer 3 clicks antes de escribir
                    product_search.click()
                    time.sleep(0.1)
                    product_search.click()
                    time.sleep(0.1)
                    product_search.click()
                    time.sleep(0.3)
                    
                    # Escribir "plan" más lento, letra por letra
                    product_search.type("plan", delay=200)  # 200ms entre cada letra
                    time.sleep(1.5)  # Esperar más tiempo para que aparezcan las sugerencias
                    
                    # Seleccionar el producto "00109 - plan -" de la lista
                    try:
                        plan_option = page.locator("li.el-select-dropdown__item:has-text('00109 - plan')")
                        if plan_option.is_visible():
                            plan_option.first.click()
                            logger.info("Producto 'plan' seleccionado")
                        else:
                            # Intentar con selector más genérico
                            plan_option = page.locator("li.el-select-dropdown__item").filter(has_text="plan").first
                            if plan_option.is_visible():
                                plan_option.click()
                                logger.info("Producto 'plan' seleccionado (selector alternativo)")
                    except Exception as e:
                        logger.warning(f"No se pudo seleccionar el producto automáticamente: {e}")
                    
                    time.sleep(0.5)
                    
                    # Buscar el campo de precio/monto
                    price_input = page.locator("input[tabindex='3'].el-input__inner")
                    if price_input.is_visible():
                        price_input.click()
                        price_input.fill(str(service["amount"]))
                        logger.info(f"Precio establecido: {service['amount']}")
                    
                    # Buscar el campo de descripción/reemplazo de nombre
                    description_area = page.locator("div.ck-content[contenteditable='true']")
                    if description_area.is_visible():
                        # Construir la descripción del plan
                        month_name = service.get("month_name", datetime.now().strftime("%B").upper())
                        period_start = service.get("period_start", payment_data["service"]["payment_date"])
                        period_end = service.get("period_end", "")
                        
                        plan_description = f"PLAN MENSUAL {month_name}\nCICLO DE FACTURACIÓN {period_start} AL {period_end}"
                        
                        description_area.click()
                        # Limpiar contenido existente
                        page.keyboard.press("Control+A")
                        page.keyboard.type(plan_description)
                        logger.info(f"Descripción agregada: {plan_description}")
                    
                    # Hacer clic en el botón "Agregar" o presionar Enter
                    add_button = page.locator("button.el-button.add.el-button--primary:has-text('Agregar')")
                    if add_button.is_visible():
                        add_button.click()
                    else:
                        page.keyboard.press("Enter")
                    
                    time.sleep(0.5)
                    
                    # Presionar ESC para cerrar el diálogo
                    page.keyboard.press("Escape")
                    logger.info("Producto agregado exitosamente")
                    
            except Exception as e:
                logger.error(f"Error agregando producto: {e}")
                raise Exception(f"Error al agregar el producto. Por favor, agregue el producto manualmente con F2.")
            
            time.sleep(1)
            
            # PASO 4: Agregar referencias
            logger.info("Agregando referencias...")
            
            try:
                # Buscar el campo de referencias/observaciones
                reference_input = page.locator("input.el-input__inner").filter(has_text="")
                
                # Buscar específicamente por contexto o intentar múltiples selectores
                possible_selectors = [
                    "input[placeholder*='referencia']",
                    "input[placeholder*='observacion']",
                    "textarea[placeholder*='observacion']",
                    "div.observations input.el-input__inner",
                    "div.references input.el-input__inner"
                ]
                
                reference_added = False
                for selector in possible_selectors:
                    try:
                        ref_field = page.locator(selector)
                        if ref_field.is_visible():
                            ref_field.fill(invoice['reference'])
                            reference_added = True
                            logger.info(f"Referencia agregada: {invoice['reference']}")
                            break
                    except:
                        continue
                
                if not reference_added:
                    logger.warning("No se encontró el campo de referencias, puede agregarlo manualmente")
                    
            except Exception as e:
                logger.warning(f"No se pudo agregar la referencia automáticamente: {e}")
            
            logger.info("Proceso de llenado completado. Revise y complete los campos faltantes.")
            
        except Exception as e:
            logger.error(f"Error en el proceso de facturación: {e}")
            raise Exception(f"Error en el proceso automático: {str(e)}. Complete los campos manualmente.")
    
    def generate_invoice_for_payment(self, payment, document_type: str = "invoice") -> bool:
        """Método principal para generar factura desde un pago
        
        Args:
            payment: Objeto de pago con todos los datos
            document_type: 'invoice' para factura, 'receipt' para boleta
        """
        try:
            doc_type_text = "factura" if document_type == "invoice" else "boleta"
            logger.info(f"Iniciando {doc_type_text} para pago ID: {payment.id}")
            
            # Extraer datos del pago
            payment_data = self.extract_payment_data(payment)
            
            # Validar datos mínimos
            if not payment_data["client"]["business_name"]:
                raise ValueError("El cliente debe tener un nombre de empresa")
            
            if not payment_data["client"]["tax_id"]:
                raise ValueError("El cliente debe tener un número de documento (RUC/DNI)")
            
            if payment_data["service"]["amount"] <= 0:
                raise ValueError("El monto del pago debe ser mayor a 0")
            
            # Lanzar proceso de facturación
            success = self.launch_qobo_invoicing(payment_data, document_type)
            
            if success:
                logger.info(f"Proceso de {doc_type_text} iniciado exitosamente")
                return True
            else:
                logger.error(f"Error en el proceso de {doc_type_text}")
                return False
                
        except Exception as e:
            logger.error(f"Error generando {doc_type_text}: {e}")
            raise

# Funciones de conveniencia para usar desde el controlador
def generate_qobo_invoice(payment):
    """Función de conveniencia para generar factura en Qobo"""
    service = QoboInvoicingService()
    return service.generate_invoice_for_payment(payment, "invoice")

def generate_qobo_receipt(payment):
    """Función de conveniencia para generar boleta en Qobo"""
    service = QoboInvoicingService()
    return service.generate_invoice_for_payment(payment, "receipt")
